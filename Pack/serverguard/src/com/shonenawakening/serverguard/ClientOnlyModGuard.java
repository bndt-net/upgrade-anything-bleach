package com.shonenawakening.serverguard;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.HashSet;
import java.util.Set;

import net.neoforged.fml.jarcontents.JarContents;
import net.neoforged.fml.loading.FMLEnvironment;
import net.neoforged.fml.loading.moddiscovery.readers.JarModsDotTomlModFileReader;
import net.neoforged.neoforgespi.locating.IModFile;
import net.neoforged.neoforgespi.locating.IModFileReader;
import net.neoforged.neoforgespi.locating.ModFileDiscoveryAttributes;

/**
 * Shonen Awakening server guard. The CurseForge pack format cannot mark a mod client-only, so a dedicated server
 * installed from it gets every client mod, and several of them stop the server at start-up (they touch client classes
 * in their constructor). This early FML reader runs before NeoForge's own: on a dedicated server, a jar whose
 * {@code [[mods]]} id is in {@code client-only-mods.txt} is handed back as an empty library, so the mod is never
 * constructed and none of its code or mixins load. On a client it reads nothing and every mod loads as usual.
 */
public final class ClientOnlyModGuard implements IModFileReader {
    private static final System.Logger LOG = System.getLogger("ShonenServerGuard");
    private static final String MODS_TOML = "META-INF/neoforge.mods.toml";
    private static final Set<String> CLIENT_ONLY = load();
    private static Boolean server;

    @Override
    public int getPriority() {
        return 10_000; // ahead of every built-in reader (they use at most HIGHEST_SYSTEM_PRIORITY = 1000)
    }

    @Override
    public IModFile read(JarContents jar, ModFileDiscoveryAttributes attributes) {
        if (!dedicatedServer() || !jar.containsFile(MODS_TOML)) {
            return null;
        }
        String hit = clientOnlyId(jar);
        if (hit == null) {
            return null;
        }
        LOG.log(System.Logger.Level.INFO, "Dedicated server: not loading client-only mod ''{0}'' ({1})", hit, jar.getPrimaryPath().getFileName());
        IModFile empty = IModFile.create(JarContents.empty(jar.getPrimaryPath()), JarModsDotTomlModFileReader::manifestParser,
                IModFile.Type.LIBRARY, attributes);
        try {
            jar.close();
        } catch (IOException e) {
            LOG.log(System.Logger.Level.WARNING, "Could not close " + jar.getPrimaryPath(), e);
        }
        return empty;
    }

    private static boolean dedicatedServer() {
        if (server == null) {
            boolean s;
            try {
                // FMLEnvironment.getDist() by reflection: Dist lives in another jar this is not compiled against
                Object dist = FMLEnvironment.class.getMethod("getDist").invoke(null);
                s = "DEDICATED_SERVER".equals(String.valueOf(dist));
            } catch (ReflectiveOperationException | RuntimeException | LinkageError e) {
                s = false; // unknown: do nothing
            }
            server = s;
            LOG.log(System.Logger.Level.INFO, "Shonen Awakening server guard: {0}", s
                    ? "dedicated server, " + CLIENT_ONLY.size() + " client-only mods will not be loaded"
                    : "client, nothing to do");
        }
        return server;
    }

    /** The first {@code [[mods]]} id in the jar's neoforge.mods.toml that is client-only, or null. */
    private static String clientOnlyId(JarContents jar) {
        try (InputStream in = jar.openFile(MODS_TOML)) {
            if (in == null) {
                return null;
            }
            BufferedReader r = new BufferedReader(new InputStreamReader(in, StandardCharsets.UTF_8));
            boolean inMods = false;
            for (String line; (line = r.readLine()) != null; ) {
                String t = line.strip();
                if (t.startsWith("[")) {
                    int hash = t.indexOf('#'); // a header may carry a comment: [[mods]] #mandatory
                    inMods = (hash >= 0 ? t.substring(0, hash) : t).replace(" ", "").replace("\t", "").equals("[[mods]]");
                    continue;
                }
                if (inMods && t.startsWith("modId")) {
                    int eq = t.indexOf('=');
                    if (eq < 0) {
                        continue;
                    }
                    String v = t.substring(eq + 1).strip();
                    int hash = v.indexOf('#');
                    if (hash >= 0 && !(v.startsWith("\"") && v.indexOf('"', 1) < hash)) {
                        v = v.substring(0, hash).strip();
                    }
                    if (v.length() >= 2 && (v.charAt(0) == '"' || v.charAt(0) == '\'')) {
                        int end = v.indexOf(v.charAt(0), 1);
                        v = end > 0 ? v.substring(1, end) : v;
                    }
                    if (CLIENT_ONLY.contains(v)) {
                        return v;
                    }
                }
            }
        } catch (IOException e) {
            LOG.log(System.Logger.Level.WARNING, "Could not read " + MODS_TOML + " of " + jar.getPrimaryPath(), e);
        }
        return null;
    }

    private static Set<String> load() {
        Set<String> ids = new HashSet<>();
        try (InputStream in = ClientOnlyModGuard.class.getResourceAsStream("/client-only-mods.txt")) {
            if (in != null) {
                for (String line : new String(in.readAllBytes(), StandardCharsets.UTF_8).split("\\R")) {
                    String t = line.strip();
                    if (!t.isEmpty() && !t.startsWith("#")) {
                        ids.add(t);
                    }
                }
            }
        } catch (IOException e) {
            LOG.log(System.Logger.Level.WARNING, "Could not read client-only-mods.txt", e);
        }
        return Set.copyOf(ids);
    }
}

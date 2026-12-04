import java.io.File;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;

import net.neoforged.api.distmarker.Dist;
import net.neoforged.fml.loading.FMLLoader;
import net.neoforged.fml.startup.StartupArgs;

/**
 * Starts a headless FML loader (dedicated-server dist, no mods constructed, no world, no server), bootstraps the vanilla
 * registries and hands over to com.bleachmod.structure.StructurePreview in the game layer. Run by render_structures.py
 * as a single-file source program: java [vm args] -cp <runtime classpath> PreviewLauncher.java <game dir> <preview args>
 */
public class PreviewLauncher {
    public static void main(String[] a) throws Exception {
        List<File> cp = new ArrayList<>();
        for (String s : System.getProperty("java.class.path").split(File.pathSeparator)) cp.add(new File(s));
        Path game = Path.of(a[0]);
        Files.createDirectories(game);
        StartupArgs args = new StartupArgs(game, true, Dist.DEDICATED_SERVER, true, new String[0], new HashSet<>(), cp,
                PreviewLauncher.class.getClassLoader());
        FMLLoader loader = FMLLoader.create(args);
        ClassLoader gcl = loader.getCurrentClassLoader();
        Thread.currentThread().setContextClassLoader(gcl);
        Class.forName("net.minecraft.SharedConstants", true, gcl).getMethod("tryDetectVersion").invoke(null);
        Class.forName("net.minecraft.server.Bootstrap", true, gcl).getMethod("bootStrap").invoke(null);
        String[] rest = new String[a.length - 1];
        System.arraycopy(a, 1, rest, 0, rest.length);
        Class.forName("com.bleachmod.structure.StructurePreview", true, gcl).getMethod("run", String[].class)
                .invoke(null, (Object) rest);
        System.exit(0);
    }
}

package cn.hongwan;

import cn.hongwan.Ui.Photo;
import com.mojang.blaze3d.platform.NativeImage;
import java.awt.image.BufferedImage;
import java.io.IOException;
import java.io.InputStream;
import java.nio.file.Path;
import javax.imageio.ImageIO;
import javax.imageio.stream.MemoryCacheImageInputStream;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.texture.DynamicTexture;
import net.minecraft.resources.ResourceLocation;

/** Client render thread only. The mod contains no photos, and writes no image or cache files. */
final class UiPhotos {
    private static final ResourceLocation[] textures = new ResourceLocation[Photo.values().length];
    private static int mask;
    private static boolean loaded;

    private UiPhotos() {}
    static int available() { return mask; }
    static ResourceLocation texture(Photo page) { return textures[page.ordinal()]; }

    private static final class LocalTexture extends DynamicTexture {
        LocalTexture(NativeImage pixels) { super(pixels); }
        // Keep the player's pictures out of Minecraft's debug texture dumps.
        @Override public void m_276079_(ResourceLocation id, Path path) {}
    }

    static BufferedImage decode(Photo page, InputStream source) throws IOException {
        var readers = ImageIO.getImageReadersByFormatName("JPEG");
        if (!readers.hasNext()) return null;
        var reader = readers.next();
        try (var stream = new MemoryCacheImageInputStream(source)) {
            reader.setInput(stream, true, true);
            // The hard-coded viewports must not be applied to an image with unexpected dimensions.
            if (reader.getWidth(0) != page.width || reader.getHeight(0) != page.height) return null;
            return reader.read(0);
        } finally {
            reader.dispose();
        }
    }

    static int abgr(int argb) {
        return (argb & 0xff00ff00) | ((argb >>> 16) & 255) | ((argb & 255) << 16);
    }

    static void load(Minecraft mc) {
        if (loaded) return;
        loaded = true;
        for (Photo page : Photo.values()) {
            try {
                var source = new ResourceLocation("hongwan", "photos/" + page.file + ".jpg");
                var res = mc.m_91098_().m_213713_(source);
                if (res.isEmpty()) continue;
                BufferedImage img;
                try (var input = res.get().m_215507_()) {
                    img = decode(page, input);
                }
                if (img == null) continue;
                var id = new ResourceLocation("hongwan", "local/album/" + page.file);
                var pixels = new NativeImage(page.width, page.height, false);
                LocalTexture texture = null;
                try {
                    int[] row = new int[page.width];
                    for (int y = 0; y < page.height; y++) {
                        img.getRGB(0, y, page.width, 1, row, 0, page.width);
                        for (int x = 0; x < page.width; x++) pixels.m_84988_(x, y, abgr(row[x]));
                    }
                    texture = new LocalTexture(pixels);
                    texture.m_117960_(true, false);
                    mc.m_91097_().m_118495_(id, texture);
                    textures[page.ordinal()] = id;
                    mask |= page.bit();
                } finally {
                    img.flush();
                    if (texture == null) pixels.close();
                    else if (texture(page) == null) texture.close();
                }
            } catch (IOException | RuntimeException unavailable) {
                // Missing or unreadable optional photos never block the story or replace the fallback sprite.
            }
        }
    }

    static void clear(Minecraft mc) {
        if (!loaded) return;
        loaded = false;
        mask = 0;
        for (int i = 0; i < textures.length; i++) {
            if (textures[i] != null) mc.m_91097_().m_118513_(textures[i]);
            textures[i] = null;
        }
    }
}

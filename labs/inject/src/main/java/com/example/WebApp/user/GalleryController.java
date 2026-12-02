package com.example.WebApp.user;

import java.io.IOException;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Locale;
import java.util.stream.Stream;
import org.springframework.core.io.Resource;
import org.springframework.core.io.UrlResource;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.util.UriUtils;

/**
 * A real gallery over files saved by the existing upload controller.
 * Deliberately does not modify the original LFI show_image implementation.
 */
@Controller
public class GalleryController {
    private static final Path UPLOADS = Paths.get("/var/www/WebApp/src/main/uploads/");
    private static final String PHOTO_FILE = "^[0-9a-f]{32}-.+\\.(png|jpg|jpeg|gif|webp)$";

    public static final class Photo {
        private final String name;
        private final String url;
        private final String previewUrl;
        private final long bytes;
        private final long updated;

        Photo(String name, String url, String previewUrl, long bytes, long updated) {
            this.name = name;
            this.url = url;
            this.previewUrl = previewUrl;
            this.bytes = bytes;
            this.updated = updated;
        }
        public String getName() { return name; }
        public String getUrl() { return url; }
        public String getPreviewUrl() { return previewUrl; }
        public long getBytes() { return bytes; }
        public long getUpdated() { return updated; }
    }

    @GetMapping("/gallery")
    public String gallery(@RequestParam(name="q", defaultValue="") String q, Model model) throws IOException {
        String search = q.trim().toLowerCase(Locale.ROOT);
        if (search.length() > 80) search = search.substring(0, 80);
        List<Photo> photos = new ArrayList<>();
        if (Files.isDirectory(UPLOADS)) {
            try (Stream<Path> stored = Files.list(UPLOADS)) {
                for (Path path : (Iterable<Path>) stored::iterator) {
                    if (!Files.isRegularFile(path) || Files.isSymbolicLink(path)) continue;
                    String filename = path.getFileName().toString();
                    if (!filename.matches(PHOTO_FILE)) continue;
                    String display = filename.substring(33);
                    if (!display.toLowerCase(Locale.ROOT).contains(search)) continue;
                    String encoded = URLEncoder.encode(filename, StandardCharsets.UTF_8.name());
                    String safePath = UriUtils.encodePathSegment(filename, StandardCharsets.UTF_8);
                    photos.add(new Photo(
                        display, "/gallery/image/" + safePath,
                        "/show_image?img=" + encoded, Files.size(path),
                        Files.getLastModifiedTime(path).toMillis()
                    ));
                }
            }
        }
        photos.sort(Comparator.comparingLong(Photo::getUpdated).reversed());
        if (photos.size() > 48) photos = new ArrayList<>(photos.subList(0, 48));
        model.addAttribute("photos", photos);
        model.addAttribute("q", search);
        return "gallery";
    }

    // Normal photos use a safe path and correct MIME. The intentionally
    // unsafe show_image UrlResource route remains independent and unchanged.
    @GetMapping("/gallery/image/{filename:.+}")
    public ResponseEntity<Resource> photo(@PathVariable String filename) throws IOException {
        if (!filename.matches(PHOTO_FILE)) return ResponseEntity.status(HttpStatus.NOT_FOUND).build();
        Path file = UPLOADS.resolve(filename).normalize();
        if (!file.getParent().equals(UPLOADS) || !Files.isRegularFile(file) || Files.isSymbolicLink(file)) {
            return ResponseEntity.status(HttpStatus.NOT_FOUND).build();
        }
        String extension = filename.substring(filename.lastIndexOf('.') + 1);
        MediaType type;
        switch (extension) {
            case "png": type = MediaType.IMAGE_PNG; break;
            case "gif": type = MediaType.IMAGE_GIF; break;
            case "webp": type = MediaType.parseMediaType("image/webp"); break;
            default: type = MediaType.IMAGE_JPEG;
        }
        return ResponseEntity.ok().contentType(type).body(new UrlResource(file.toUri()));
    }
}

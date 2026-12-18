package com.example.WebApp.user;
import java.io.IOException;
import java.net.MalformedURLException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.nio.file.StandardCopyOption;
import java.util.Arrays;
import java.util.UUID;
import com.example.WebApp.security.FlagVault;
import org.springframework.core.io.Resource;
import org.springframework.core.io.UrlResource;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.util.StringUtils;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.ResponseBody;
import org.springframework.web.util.UriUtils;
import org.springframework.web.multipart.MultipartFile;

@Controller
public class UserController {
    private static final String UPLOADED_FOLDER = "/var/www/WebApp/src/main/uploads/";
    @GetMapping("/")
    public String home() { return "index"; }
    @GetMapping("/blogs")
    public String blogs() { return "blogs"; }
    @GetMapping("/register")
    public String register() { return "register"; }
    @GetMapping("/upload")
    public String uploadPage() { return "upload"; }

    @PostMapping("/upload")
    public String upload(@RequestParam("file") MultipartFile file, Model model) throws IOException {
        if (file.isEmpty()) {
            model.addAttribute("error", "Choose an image before uploading.");
            return "upload";
        }
        String submittedName = StringUtils.cleanPath(
            file.getOriginalFilename() == null ? "image.png" : file.getOriginalFilename()
        ).replace((char) 92, '/');
        // Keep the intentionally vulnerable show_image UrlResource endpoint,
        // but never let a multipart filename write outside the upload directory.
        String originalName = StringUtils.getFilename(submittedName);
        if (originalName == null || originalName.isEmpty() || ".".equals(originalName) || "..".equals(originalName)) {
            model.addAttribute("error", "Choose a valid image filename.");
            return "upload";
        }
        String extension = "";
        int dot = originalName.lastIndexOf('.');
        if (dot >= 0) extension = originalName.substring(dot).toLowerCase();
        // Like the original application, validation relies on the supplied filename extension.
        if (!Arrays.asList(".png", ".jpg", ".jpeg", ".webp", ".gif").contains(extension)) {
            model.addAttribute("error", "Only image files are accepted.");
            return "upload";
        }
        String storedName = UUID.randomUUID().toString().replace("-", "") + "-" + originalName;
        Path uploadRoot = Paths.get(UPLOADED_FOLDER).toAbsolutePath().normalize();
        Path destination = uploadRoot.resolve(storedName).normalize();
        if (!uploadRoot.equals(destination.getParent())) {
            model.addAttribute("error", "Invalid upload path.");
            return "upload";
        }
        Files.copy(file.getInputStream(), destination, StandardCopyOption.REPLACE_EXISTING);
        model.addAttribute("imageUrl", "/show_image?img=" + storedName);
        model.addAttribute("imagePreviewUrl", "/gallery/image/" + UriUtils.encodePathSegment(storedName, StandardCharsets.UTF_8));
        return "upload";
    }

    @GetMapping("/show_image")
    public ResponseEntity<Resource> getImage(@RequestParam("img") String name) throws MalformedURLException {
        // Intentional reconstruction of the original vulnerable UrlResource path construction.
        String fileName = UPLOADED_FOLDER + name;
        Path path = Paths.get(fileName);
        Resource resource = new UrlResource(path.toUri());
        return ResponseEntity.ok().contentType(MediaType.IMAGE_JPEG).body(resource);
    }
    @GetMapping("/release_notes")
    public String releaseNotes() { return "release_notes"; }
    @GetMapping("/health")
    @ResponseBody
    public String health() { return FlagVault.ready() ? "ok" : "starting"; }
}

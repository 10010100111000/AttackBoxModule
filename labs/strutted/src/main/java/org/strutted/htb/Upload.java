package org.strutted.htb;

import com.opensymphony.xwork2.ActionSupport;
import org.apache.commons.io.FileUtils;
import org.apache.commons.lang3.StringUtils;
import org.apache.struts2.ServletActionContext;
import javax.servlet.http.HttpServletRequest;
import java.io.File;
import java.io.FileInputStream;
import java.io.InputStream;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.UUID;

public class Upload extends ActionSupport {
    private File upload;
    private String uploadFileName;
    private String uploadContentType;
    private String imagePath;
    private String shortenedUrl;
    private final URLMapping urlMapping = new URLMapping();

    @Override
    public String execute() {
        HttpServletRequest request = ServletActionContext.getRequest();
        boolean noFileSelected = upload == null || StringUtils.isBlank(uploadFileName);
        if (noFileSelected) {
            if ("POST".equalsIgnoreCase(request.getMethod())) addActionError("Please select an image to upload.");
            return INPUT;
        }
        if (!isAllowedContentType(uploadContentType)) {
            addActionError("Only JPEG, PNG and GIF images can be uploaded.");
            return INPUT;
        }
        if (!isImageByMagicBytes(upload)) {
            addActionError("The uploaded file does not appear to be a valid image.");
            return INPUT;
        }
        String baseUploadDirectory = System.getProperty("user.dir") + "/webapps/ROOT/uploads/";
        File baseDirectory = new File(baseUploadDirectory);
        if (!baseDirectory.exists() && !baseDirectory.mkdirs()) {
            addActionError("The image storage directory is unavailable.");
            return INPUT;
        }
        String timestamp = new SimpleDateFormat("yyyyMMdd_HHmmss").format(new Date());
        File timeDirectory = new File(baseDirectory, timestamp);
        if (!timeDirectory.exists() && !timeDirectory.mkdirs()) {
            addActionError("The upload session could not be created.");
            return INPUT;
        }
        // The legacy Struts upload path is intentionally retained for CVE-2024-53677 training.
        String relativeImagePath = "uploads/" + timestamp + "/" + uploadFileName;
        this.imagePath = relativeImagePath;
        try {
            File destination = new File(timeDirectory, uploadFileName);
            FileUtils.copyFile(upload, destination);
            String shortId = UUID.randomUUID().toString().replace("-", "").substring(0, 8);
            if (!urlMapping.saveMapping(shortId, relativeImagePath)) {
                addActionError("The share link could not be saved. Please try again.");
                return INPUT;
            }
            String host = request.getHeader("X-Forwarded-Host");
            if (StringUtils.isBlank(host)) host = request.getHeader("Host");
            if (StringUtils.isBlank(host)) host = request.getServerName();
            this.shortenedUrl = request.getScheme() + "://" + host + "/s/" + shortId;
            addActionMessage("Your image is ready to share.");
            return SUCCESS;
        } catch (Exception exception) {
            addActionError("The image could not be stored: " + exception.getMessage());
            exception.printStackTrace();
            return INPUT;
        }
    }

    private boolean isAllowedContentType(String contentType) {
        if (contentType == null) return false;
        String[] allowed = {"image/jpeg", "image/png", "image/gif"};
        for (String type : allowed) if (type.equalsIgnoreCase(contentType)) return true;
        return false;
    }

    private boolean isImageByMagicBytes(File file) {
        byte[] header = new byte[8];
        try (InputStream input = new FileInputStream(file)) {
            int count = input.read(header, 0, header.length);
            if (count < header.length) return false;
            boolean jpeg = header[0] == (byte) 0xFF && header[1] == (byte) 0xD8 && header[2] == (byte) 0xFF;
            boolean png = header[0] == (byte) 0x89 && header[1] == (byte) 0x50 && header[2] == (byte) 0x4E && header[3] == (byte) 0x47;
            boolean gif = header[0] == (byte) 0x47 && header[1] == (byte) 0x49 && header[2] == (byte) 0x46 && header[3] == (byte) 0x38 && (header[4] == (byte) 0x37 || header[4] == (byte) 0x39) && header[5] == (byte) 0x61;
            return jpeg || png || gif;
        } catch (Exception exception) {
            return false;
        }
    }

    public File getUpload() { return upload; }
    public void setUpload(File upload) { this.upload = upload; }
    public String getUploadFileName() { return uploadFileName; }
    public void setUploadFileName(String uploadFileName) { this.uploadFileName = uploadFileName; }
    public String getUploadContentType() { return uploadContentType; }
    public void setUploadContentType(String uploadContentType) { this.uploadContentType = uploadContentType; }
    public String getImagePath() { return imagePath; }
    public String getShortenedUrl() { return shortenedUrl; }
}

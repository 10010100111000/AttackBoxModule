package org.strutted.htb;
import com.opensymphony.xwork2.ActionSupport;
import java.io.InputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
public class DownloadAction extends ActionSupport {
    private InputStream inputStream;
    @Override public String execute() {
        try {
            Path bundle = Paths.get("/var/lib/strutted/download/strutted.zip");
            if (!Files.isRegularFile(bundle)) {
                addActionError("The project bundle is temporarily unavailable.");
                return ERROR;
            }
            inputStream = Files.newInputStream(bundle);
            return SUCCESS;
        } catch (Exception exception) {
            addActionError("The project bundle could not be opened.");
            return ERROR;
        }
    }
    public InputStream getInputStream() { return inputStream; }
}

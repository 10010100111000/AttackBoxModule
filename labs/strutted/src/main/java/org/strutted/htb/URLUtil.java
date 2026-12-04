package org.strutted.htb;
import com.opensymphony.xwork2.ActionSupport;
import org.apache.struts2.ServletActionContext;
public class URLUtil extends ActionSupport {
    private String id;
    private String storedImagePath;
    @Override public String execute() {
        if (id == null || !id.matches("[a-f0-9]{8}")) {
            ServletActionContext.getResponse().setStatus(404);
            addActionError("The requested image link is invalid.");
            return ERROR;
        }
        storedImagePath = new URLMapping().getImagePath(id);
        if (storedImagePath == null) {
            ServletActionContext.getResponse().setStatus(404);
            addActionError("The requested image is no longer available.");
            return ERROR;
        }
        return SUCCESS;
    }
    public String getId() { return id; }
    public void setId(String id) { this.id = id; }
    public String getImagePath() { return storedImagePath; }
}

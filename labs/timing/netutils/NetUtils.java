import java.io.BufferedReader;
import java.io.InputStreamReader;

public class NetUtils {
    public static void main(String[] args) throws Exception {
        BufferedReader reader = new BufferedReader(new InputStreamReader(System.in));
        System.out.println("netutils v0.1");
        while (true) {
            System.out.println("Select one option:");
            System.out.println("[0] FTP");
            System.out.println("[1] HTTP");
            System.out.println("[2] Quit");
            System.out.print("Input >> ");
            System.out.flush();
            String choice = reader.readLine();
            if (choice == null) {
                break;
            }
            choice = choice.trim();
            if ("2".equals(choice)) {
                break;
            }
            if ("0".equals(choice) || "1".equals(choice)) {
                System.out.print("Enter Url: ");
                System.out.flush();
                String url = reader.readLine();
                if (url == null || url.trim().isEmpty()) {
                    continue;
                }
                ProcessBuilder pb = new ProcessBuilder("axel", url.trim());
                pb.inheritIO();
                Process p = pb.start();
                p.waitFor();
            } else {
                System.out.println("Invalid option.");
            }
        }
    }
}

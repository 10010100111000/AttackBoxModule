import java.io.BufferedReader;
import java.io.InputStreamReader;

public class NetUtils {
    private static void runDownloader(String program, String target) throws Exception {
        ProcessBuilder builder = new ProcessBuilder(program, target);
        builder.inheritIO();
        Process process = builder.start();
        int status = process.waitFor();
        if (status != 0) {
            System.out.println(program + " exited with status " + status);
        }
    }

    private static String ftpTarget(String value) {
        String target = value.trim();
        if (target.regionMatches(true, 0, "ftp://", 0, 6)) {
            return target;
        }
        return "ftp://" + target;
    }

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

            if ("0".equals(choice)) {
                System.out.print("Enter Url+File: ");
                System.out.flush();
                String target = reader.readLine();
                if (target == null || target.trim().isEmpty()) {
                    continue;
                }
                runDownloader("wget", ftpTarget(target));
            } else if ("1".equals(choice)) {
                System.out.print("Enter Url: ");
                System.out.flush();
                String target = reader.readLine();
                if (target == null || target.trim().isEmpty()) {
                    continue;
                }
                runDownloader("axel", target.trim());
            } else {
                System.out.println("Invalid option.");
            }
        }
    }
}

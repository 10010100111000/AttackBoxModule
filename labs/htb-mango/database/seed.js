var mangoDb = db.getSiblingDB("mango");
mangoDb.users.drop();

mangoDb.users.insertMany([
    {
        username: "admin",
        password: "t9KcS3>!0B#2",
        email: "admin@mango.ttp",
        service_reference: "TTP{mngowebx7k2p4q6r}"
    },
    {
        username: "mango",
        password: "h3mXK8RhU~f{]f5H",
        email: "mango@mango.ttp"
    }
]);

mangoDb.users.createIndex({ username: 1 });

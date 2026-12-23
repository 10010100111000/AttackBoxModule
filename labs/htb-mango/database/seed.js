var mangoDb = db.getSiblingDB("mango");

mangoDb.users.updateOne(
    { username: "admin" },
    {
        $setOnInsert: {
            username: "admin",
            password: "t9KcS3>!0B#2",
            email: "admin@mango.ttp",
            service_reference: "TTP{mngowebx7k2p4q6r}"
        }
    },
    { upsert: true }
);

mangoDb.users.updateOne(
    { username: "mango" },
    {
        $setOnInsert: {
            username: "mango",
            password: "h3mXK8RhU~f{]f5H",
            email: "mango@mango.ttp"
        }
    },
    { upsert: true }
);

mangoDb.users.createIndex({ username: 1 });

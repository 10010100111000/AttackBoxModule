var mangoDb = db.getSiblingDB("mango");

// The two ObjectIds and the username/password fields are transcribed from
// public dumps of the original mango.users collection.
// service_reference is the only TryToPwn teaching addition.
mangoDb.users.updateOne(
    { username: "admin" },
    {
        $setOnInsert: {
            _id: ObjectId("5d8e25334f3bf1432628927b"),
            username: "admin",
            password: "t9KcS3>!0B#2",
            service_reference: "TTP{mango2c4d6f7k3p5}"
        }
    },
    { upsert: true }
);

mangoDb.users.updateOne(
    { username: "mango" },
    {
        $setOnInsert: {
            _id: ObjectId("5d8e25364f3bf1432628927c"),
            username: "mango",
            password: "h3mXK8RhU~f{]f5H"
        }
    },
    { upsert: true }
);

<?php

final class Database
{
    private static ?Database $instance = null;
    private mysqli $connection;

    public function __construct(array $config)
    {
        mysqli_report(MYSQLI_REPORT_OFF);
        $this->connection = new mysqli(
            $config['DB_HOST'],
            $config['DB_USERNAME'],
            $config['DB_PASSWORD'],
            $config['DB_DATABASE']
        );
        if ($this->connection->connect_errno) {
            throw new RuntimeException('Database connection failed.');
        }
        $this->connection->set_charset('utf8mb4');
        self::$instance = $this;
    }

    public static function getDatabase(): Database
    {
        if (!self::$instance) {
            throw new RuntimeException('Database has not been initialized.');
        }
        return self::$instance;
    }

    public function query(string $sql, array $params = [], bool $return = true)
    {
        $statement = $this->connection->prepare($sql);
        if (!$statement) {
            return false;
        }

        if ($params) {
            $types = '';
            $values = [];
            foreach ($params as $type => $items) {
                $types .= str_repeat((string)$type, count($items));
                foreach ($items as $item) {
                    $values[] = $item;
                }
            }

            $references = [];
            foreach ($values as $index => &$value) {
                $references[$index] = &$value;
            }
            if (!$statement->bind_param($types, ...$references)) {
                $statement->close();
                return false;
            }
            unset($value);
        }

        if (!$statement->execute()) {
            $statement->close();
            return false;
        }

        if (!$return) {
            $statement->close();
            return true;
        }

        $result = $statement->get_result();
        $statement->close();
        return $result;
    }
}

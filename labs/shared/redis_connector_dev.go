package main

import (
	"bufio"
	"errors"
	"fmt"
	"io"
	"net"
	"strconv"
	"strings"
	"time"
)

// Reconstructed Go RESP client matching the observed AUTH -> INFO behavior.
// The original HTB ELF is not claimed to be byte-for-byte reproduced.
const redisPassword = "F2WHqJUz2WEz=Gqq"

func writeCommand(writer *bufio.Writer, args ...string) error {
	if _, err := fmt.Fprintf(writer, "*%d\r\n", len(args)); err != nil {
		return err
	}
	for _, arg := range args {
		if _, err := fmt.Fprintf(writer, "$%d\r\n%s\r\n", len(arg), arg); err != nil {
			return err
		}
	}
	return writer.Flush()
}

func readResponse(reader *bufio.Reader) (string, error) {
	prefix, err := reader.ReadByte()
	if err != nil {
		return "", err
	}
	line, err := reader.ReadString('\n')
	if err != nil {
		return "", err
	}
	switch prefix {
	case '+':
		return strings.TrimSpace(line), nil
	case '-':
		return "", errors.New(strings.TrimSpace(line))
	case ':':
		return strings.TrimSpace(line), nil
	case '$':
		length, err := strconv.Atoi(strings.TrimSpace(line))
		if err != nil {
			return "", err
		}
		if length < 0 {
			return "", nil
		}
		data := make([]byte, length+2)
		if _, err := io.ReadFull(reader, data); err != nil {
			return "", err
		}
		return string(data[:length]), nil
	default:
		return "", fmt.Errorf("unexpected RESP prefix %q", prefix)
	}
}

func main() {
	fmt.Println("[+] Logging to redis instance using password...")
	connection, err := net.DialTimeout("tcp", "127.0.0.1:6379", 5*time.Second)
	if err != nil {
		fmt.Printf("Redis connection failed: %v\n", err)
		return
	}
	defer connection.Close()

	reader := bufio.NewReader(connection)
	writer := bufio.NewWriter(connection)
	if err := writeCommand(writer, "AUTH", redisPassword); err != nil {
		fmt.Printf("AUTH write failed: %v\n", err)
		return
	}
	if response, err := readResponse(reader); err != nil || response != "OK" {
		fmt.Printf("AUTH failed: %v %s\n", err, response)
		return
	}
	if err := writeCommand(writer, "INFO", "server"); err != nil {
		fmt.Printf("INFO write failed: %v\n", err)
		return
	}
	info, err := readResponse(reader)
	if err != nil {
		fmt.Printf("INFO failed: %v\n", err)
		return
	}
	fmt.Println("INFO command result:")
	fmt.Print(info)
}

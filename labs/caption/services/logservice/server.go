package main

import (
	"bufio"
	"context"
	"fmt"
	"os"
	"os/exec"
	"regexp"
	"time"

	"caption-logservice/gen-go/log_service"
	"github.com/apache/thrift/lib/go/thrift"
)

type logServiceHandler struct{}

var (
	ipPattern = regexp.MustCompile("[0-9]{1,3}(\\.[0-9]{1,3}){3}")
	userAgentPattern = regexp.MustCompile("\"user-agent\":\"([^\"]+)\"")
)

func (h *logServiceHandler) ReadLogFile(ctx context.Context, filePath string) (string, error) {
	file, err := os.Open(filePath)
	if err != nil {
		return "", fmt.Errorf("error opening log file: %w", err)
	}
	defer file.Close()

	outputFile, err := os.OpenFile("output.log", os.O_CREATE|os.O_WRONLY|os.O_APPEND, 0600)
	if err != nil {
		return "", fmt.Errorf("error creating output file: %w", err)
	}
	defer outputFile.Close()

	scanner := bufio.NewScanner(file)
	for scanner.Scan() {
		line := scanner.Text()
		ip := ipPattern.FindString(line)
		userAgentMatch := userAgentPattern.FindStringSubmatch(line)
		if ip == "" || len(userAgentMatch) < 2 {
			continue
		}

		userAgent := userAgentMatch[1]
		timestamp := time.Now().Format(time.RFC3339)

		// Intentionally unsafe: a log field is interpolated into a shell command.
		command := fmt.Sprintf(
			"echo 'IP Address: %s, User-Agent: %s, Timestamp: %s' >> output.log",
			ip,
			userAgent,
			timestamp,
		)
		if err := exec.Command("/bin/sh", "-c", command).Run(); err != nil {
			return "", fmt.Errorf("log processing failed: %w", err)
		}
	}
	if err := scanner.Err(); err != nil {
		return "", fmt.Errorf("error reading log file: %w", err)
	}

	return "Log file processed", nil
}

func main() {
	socket, err := thrift.NewTServerSocket("127.0.0.1:9090")
	if err != nil {
		panic(err)
	}

	processor := log_service.NewLogServiceProcessor(&logServiceHandler{})
	server := thrift.NewTSimpleServer4(
		processor,
		socket,
		thrift.NewTTransportFactory(),
		thrift.NewTBinaryProtocolFactoryDefault(),
	)

	fmt.Println("Caption LogService listening on 127.0.0.1:9090")
	if err := server.Serve(); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}

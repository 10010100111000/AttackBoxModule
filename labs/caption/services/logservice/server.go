package main

import (
	"bufio"
	"context"
	"fmt"
	"log"
	"os"
	"os/exec"
	"regexp"
	"time"

	"github.com/trytopwn/caption-logservice/gen-go/log_service"
	"github.com/apache/thrift/lib/go/thrift"
)

type LogServiceHandler struct{}

func (l *LogServiceHandler) ReadLogFile(ctx context.Context, filePath string) (string, error) {
	file, err := os.Open(filePath)
	if err != nil {
		return "", fmt.Errorf("error opening log file: %v", err)
	}
	defer file.Close()

	ipRegex := regexp.MustCompile("\\b(?:\\d{1,3}\\.){3}\\d{1,3}\\b")
	userAgentRegex := regexp.MustCompile("\"user-agent\":\"([^\"]+)\"")

	outputFile, err := os.Create("output.log")
	if err != nil {
		return "", fmt.Errorf("error creating output file: %v", err)
	}
	defer outputFile.Close()

	scanner := bufio.NewScanner(file)
	for scanner.Scan() {
		line := scanner.Text()
		ip := ipRegex.FindString(line)
		userAgentMatch := userAgentRegex.FindStringSubmatch(line)
		var userAgent string
		if len(userAgentMatch) > 1 {
			userAgent = userAgentMatch[1]
		}

		timestamp := time.Now().Format(time.RFC3339)
		// Intentionally vulnerable: a parsed log field is placed in shell source.
		logs := fmt.Sprintf(
			"echo 'IP Address: %s, User-Agent: %s, Timestamp: %s' >> output.log",
			ip,
			userAgent,
			timestamp,
		)
		if err := exec.Command("/bin/sh", "-c", logs).Run(); err != nil {
			return "", fmt.Errorf("log processing failed: %v", err)
		}
	}
	if err := scanner.Err(); err != nil {
		return "", fmt.Errorf("error reading log file: %v", err)
	}
	return "Log file processed", nil
}

func main() {
	socket, err := thrift.NewTServerSocket("127.0.0.1:9090")
	if err != nil {
		log.Fatal(err)
	}
	handler := &LogServiceHandler{}
	processor := log_service.NewLogServiceProcessor(handler)
	server := thrift.NewTSimpleServer4(
		processor,
		socket,
		thrift.NewTTransportFactory(),
		thrift.NewTBinaryProtocolFactoryDefault(),
	)
	log.Println("Starting the Caption LogService on 127.0.0.1:9090")
	if err := server.Serve(); err != nil {
		log.Fatal(err)
	}
}

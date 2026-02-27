package main

import (
	"encoding/json"
	"flag"
	"fmt"
	"log"
	"os"
	"strconv"
	"text/tabwriter"

	"github.com/subairkb777/motadata-go/pkg/motadata"
)

var client *motadata.Client

func init() {
	var err error
	client, err = motadata.NewClientFromEnv()
	if err != nil {
		log.Fatal("Failed to initialize client. Make sure environment variables are set:", err)
	}
}

func main() {
	if len(os.Args) < 2 {
		printUsage()
		os.Exit(1)
	}

	command := os.Args[1]

	switch command {
	case "create":
		createCommand()
	case "get":
		getCommand()
	case "update":
		updateCommand()
	case "search":
		searchCommand()
	case "upload":
		uploadCommand()
	case "list":
		listCommand()
	case "help":
		printUsage()
	default:
		fmt.Printf("Unknown command: %s\n\n", command)
		printUsage()
		os.Exit(1)
	}
}

func printUsage() {
	fmt.Println("MotaData CLI - Command Line Interface for MotaData API")
	fmt.Println("\nUsage: motadata-cli <command> [options]")
	fmt.Println("\nCommands:")
	fmt.Println("  create     Create a new request")
	fmt.Println("  get        Get a request by ID")
	fmt.Println("  update     Update a request")
	fmt.Println("  search     Search for requests")
	fmt.Println("  upload     Upload a file")
	fmt.Println("  list       List open requests")
	fmt.Println("  help       Show this help message")
	fmt.Println("\nExamples:")
	fmt.Println("  motadata-cli create -subject \"Network Issue\" -email user@example.com -priority High")
	fmt.Println("  motadata-cli get -id 123")
	fmt.Println("  motadata-cli update -id 123 -status \"In Progress\"")
	fmt.Println("  motadata-cli search -status Open -priority High")
	fmt.Println("  motadata-cli upload -file /path/to/file.pdf")
}

func createCommand() {
	fs := flag.NewFlagSet("create", flag.ExitOnError)
	subject := fs.String("subject", "", "Subject of the request (required)")
	email := fs.String("email", "", "Requester email (required)")
	description := fs.String("description", "", "Description")
	priority := fs.String("priority", "Medium", "Priority (Low, Medium, High, Urgent)")
	urgency := fs.String("urgency", "Medium", "Urgency (Low, Medium, High, Urgent)")
	category := fs.String("category", "", "Category")
	department := fs.String("department", "", "Department")

	fs.Parse(os.Args[2:])

	if *subject == "" || *email == "" {
		fmt.Println("Error: -subject and -email are required")
		fs.PrintDefaults()
		os.Exit(1)
	}

	input := &motadata.CreateRequestInput{
		Subject:        *subject,
		RequesterEmail: *email,
		Description:    *description,
		PriorityName:   *priority,
		UrgencyName:    *urgency,
		CategoryName:   *category,
		DepartmentName: *department,
	}

	request, err := client.CreateRequest(input)
	if err != nil {
		log.Fatal("Error creating request:", err)
	}

	fmt.Println("✓ Request created successfully!")
	printRequest(request)
}

func getCommand() {
	fs := flag.NewFlagSet("get", flag.ExitOnError)
	id := fs.Int("id", 0, "Request ID (required)")

	fs.Parse(os.Args[2:])

	if *id == 0 {
		fmt.Println("Error: -id is required")
		fs.PrintDefaults()
		os.Exit(1)
	}

	request, err := client.GetRequest(*id)
	if err != nil {
		log.Fatal("Error getting request:", err)
	}

	printRequest(request)
}

func updateCommand() {
	fs := flag.NewFlagSet("update", flag.ExitOnError)
	id := fs.Int("id", 0, "Request ID (required)")
	status := fs.String("status", "", "Status")
	priority := fs.String("priority", "", "Priority")
	assignee := fs.String("assignee", "", "Assignee email")
	group := fs.String("group", "", "Technician group")

	fs.Parse(os.Args[2:])

	if *id == 0 {
		fmt.Println("Error: -id is required")
		fs.PrintDefaults()
		os.Exit(1)
	}

	input := &motadata.UpdateRequestInput{}

	if *status != "" {
		input.StatusName = *status
	}
	if *priority != "" {
		input.PriorityName = *priority
	}
	if *assignee != "" {
		input.AssigneeEmail = *assignee
	}
	if *group != "" {
		input.TechnicianGroupName = *group
	}

	request, err := client.UpdateRequest(*id, input)
	if err != nil {
		log.Fatal("Error updating request:", err)
	}

	fmt.Println("✓ Request updated successfully!")
	printRequest(request)
}

func searchCommand() {
	fs := flag.NewFlagSet("search", flag.ExitOnError)
	status := fs.String("status", "", "Status filter")
	priority := fs.String("priority", "", "Priority filter")
	category := fs.String("category", "", "Category filter")

	fs.Parse(os.Args[2:])

	filters := &motadata.SearchFilter{
		StatusName:   *status,
		PriorityName: *priority,
		CategoryName: *category,
	}

	results, err := client.SearchRequests(filters)
	if err != nil {
		log.Fatal("Error searching requests:", err)
	}

	fmt.Printf("Found %d requests:\n\n", len(results))
	printRequestTable(results)
}

func uploadCommand() {
	fs := flag.NewFlagSet("upload", flag.ExitOnError)
	filePath := fs.String("file", "", "File path (required)")

	fs.Parse(os.Args[2:])

	if *filePath == "" {
		fmt.Println("Error: -file is required")
		fs.PrintDefaults()
		os.Exit(1)
	}

	attachment, err := client.UploadFile(*filePath)
	if err != nil {
		log.Fatal("Error uploading file:", err)
	}

	fmt.Println("✓ File uploaded successfully!")
	fmt.Printf("  Real Name: %s\n", attachment.RealName)
	fmt.Printf("  Ref Name:  %s\n", attachment.RefFileName)
}

func listCommand() {
	filters := &motadata.SearchFilter{
		StatusName: motadata.StatusOpen,
	}

	results, err := client.SearchRequests(filters)
	if err != nil {
		log.Fatal("Error listing requests:", err)
	}

	fmt.Printf("Open Requests (%d):\n\n", len(results))
	printRequestTable(results)
}

func printRequest(r *motadata.Request) {
	fmt.Printf("\n")
	fmt.Printf("ID:          %d\n", r.ID)
	fmt.Printf("Name:        %s\n", r.Name)
	fmt.Printf("Subject:     %s\n", r.Subject)
	fmt.Printf("Status:      %s\n", r.StatusName)
	fmt.Printf("Priority:    %s\n", r.PriorityName)
	fmt.Printf("Requester:   %s\n", r.RequesterEmail)
	if r.AssigneeEmail != "" {
		fmt.Printf("Assignee:    %s\n", r.AssigneeEmail)
	}
	if r.Description != "" {
		fmt.Printf("Description: %s\n", r.Description)
	}
	fmt.Printf("\n")
}

func printRequestTable(requests []*motadata.Request) {
	w := tabwriter.NewWriter(os.Stdout, 0, 0, 3, ' ', 0)
	fmt.Fprintln(w, "ID\tName\tSubject\tStatus\tPriority\tRequester")
	fmt.Fprintln(w, "--\t----\t-------\t------\t--------\t---------")

	for _, r := range requests {
		fmt.Fprintf(w, "%d\t%s\t%s\t%s\t%s\t%s\n",
			r.ID,
			r.Name,
			truncate(r.Subject, 30),
			r.StatusName,
			r.PriorityName,
			r.RequesterEmail,
		)
	}

	w.Flush()
}

func truncate(s string, maxLen int) string {
	if len(s) <= maxLen {
		return s
	}
	return s[:maxLen-3] + "..."
}

// JSON output helpers
func printJSON(v interface{}) {
	jsonData, err := json.MarshalIndent(v, "", "  ")
	if err != nil {
		log.Fatal("Error marshaling JSON:", err)
	}
	fmt.Println(string(jsonData))
}

func parseInt(s string) int {
	val, err := strconv.Atoi(s)
	if err != nil {
		log.Fatalf("Invalid number: %s", s)
	}
	return val
}

package main

import (
	"fmt"
	"log"

	"github.com/subairkb777/motadata-go/pkg/motadata"
)

func main() {
	fmt.Println("MotaData API Client - Basic Usage Examples")
	fmt.Println("==========================================\n")

	// Example 1: Using OAuth Authentication
	example1OAuth()

	// Example 2: Using API Key
	// example2APIKey()

	// Example 3: Create Request
	// example3CreateRequest()

	// Example 4: Update Request
	// example4UpdateRequest()

	// Example 5: Upload File
	// example5UploadFile()

	// Example 6: Search Requests
	// example6SearchRequests()
}

// Example 1: OAuth Authentication
func example1OAuth() {
	fmt.Println("Example 1: OAuth Authentication")
	fmt.Println("--------------------------------")

	client, err := motadata.NewClient(
		"https://your-server.motadata.com",
		motadata.WithOAuth(
			"your-client-id",
			"your-client-secret",
			"user@example.com",
			"your-password",
		),
	)
	if err != nil {
		log.Printf("Error creating client: %v\n", err)
		return
	}

	// Test authentication
	if err := client.Authenticate(); err != nil {
		log.Printf("Authentication failed: %v\n", err)
		return
	}

	fmt.Println("✓ Authentication successful!")
	fmt.Println()
}

// Example 2: API Key Authentication
func example2APIKey() {
	fmt.Println("Example 2: API Key Authentication")
	fmt.Println("----------------------------------")

	client, err := motadata.NewClient(
		"https://your-server.motadata.com",
		motadata.WithAPIKey("your-api-key"),
	)
	if err != nil {
		log.Printf("Error creating client: %v\n", err)
		return
	}

	// Get a request
	request, err := client.GetRequest(123)
	if err != nil {
		log.Printf("Error getting request: %v\n", err)
		return
	}

	fmt.Printf("Request: %s - Status: %s\n", request.Name, request.StatusName)
	fmt.Println()
}

// Example 3: Create Request
func example3CreateRequest() {
	fmt.Println("Example 3: Create Request")
	fmt.Println("-------------------------")

	client, err := motadata.NewClient(
		"https://your-server.motadata.com",
		motadata.WithAPIKey("your-api-key"),
	)
	if err != nil {
		log.Fatal(err)
	}

	input := &motadata.CreateRequestInput{
		Subject:        "Server Down - Production",
		RequesterEmail: "user@example.com",
		Description:    "Production server is not responding",
		PriorityName:   motadata.PriorityUrgent,
		UrgencyName:    motadata.PriorityHigh,
		ImpactName:     motadata.ImpactOnBusiness,
		CategoryName:   "Infrastructure",
		DepartmentName: "IT",
		Tags:           []string{"production", "server", "critical"},
	}

	request, err := client.CreateRequest(input)
	if err != nil {
		log.Printf("Error creating request: %v\n", err)
		return
	}

	fmt.Printf("✓ Created request: %s - %s\n", request.Name, request.Subject)
	fmt.Printf("  Priority: %s\n", request.PriorityName)
	fmt.Printf("  Status: %s\n", request.StatusName)
	fmt.Println()
}

// Example 4: Update Request
func example4UpdateRequest() {
	fmt.Println("Example 4: Update Request")
	fmt.Println("-------------------------")

	client, err := motadata.NewClient(
		"https://your-server.motadata.com",
		motadata.WithAPIKey("your-api-key"),
	)
	if err != nil {
		log.Fatal(err)
	}

	update := &motadata.UpdateRequestInput{
		StatusName:          motadata.StatusInProgress,
		AssigneeEmail:       "technician@example.com",
		TechnicianGroupName: "Level 2 Support",
	}

	request, err := client.UpdateRequest(123, update)
	if err != nil {
		log.Printf("Error updating request: %v\n", err)
		return
	}

	fmt.Printf("✓ Updated request: %s\n", request.Name)
	fmt.Printf("  New status: %s\n", request.StatusName)
	fmt.Printf("  Assignee: %s\n", request.AssigneeEmail)
	fmt.Println()
}

// Example 5: Upload File
func example5UploadFile() {
	fmt.Println("Example 5: Upload and Attach File")
	fmt.Println("----------------------------------")

	client, err := motadata.NewClient(
		"https://your-server.motadata.com",
		motadata.WithAPIKey("your-api-key"),
	)
	if err != nil {
		log.Fatal(err)
	}

	// Upload file
	attachment, err := client.UploadFile("/path/to/screenshot.png")
	if err != nil {
		log.Printf("Error uploading file: %v\n", err)
		return
	}

	fmt.Printf("✓ Uploaded file: %s\n", attachment.RealName)

	// Create request with attachment
	input := &motadata.CreateRequestInput{
		Subject:        "Bug Report with Screenshot",
		RequesterEmail: "user@example.com",
		Description:    "Application crashes on login",
		PriorityName:   motadata.PriorityHigh,
		FileAttachments: []motadata.Attachment{
			{
				RefFileName: attachment.RefFileName,
				RealName:    attachment.RealName,
			},
		},
	}

	request, err := client.CreateRequest(input)
	if err != nil {
		log.Printf("Error creating request: %v\n", err)
		return
	}

	fmt.Printf("✓ Created request with attachment: %s\n", request.Name)
	fmt.Println()
}

// Example 6: Search Requests
func example6SearchRequests() {
	fmt.Println("Example 6: Search Requests")
	fmt.Println("--------------------------")

	client, err := motadata.NewClient(
		"https://your-server.motadata.com",
		motadata.WithAPIKey("your-api-key"),
	)
	if err != nil {
		log.Fatal(err)
	}

	filters := &motadata.SearchFilter{
		StatusName:   motadata.StatusOpen,
		PriorityName: motadata.PriorityHigh,
	}

	results, err := client.SearchRequests(filters)
	if err != nil {
		log.Printf("Error searching requests: %v\n", err)
		return
	}

	fmt.Printf("Found %d high priority open requests:\n", len(results))
	for _, req := range results {
		fmt.Printf("  - %s: %s\n", req.Name, req.Subject)
	}
	fmt.Println()
}

// Example 7: Using Environment Variables
func example7FromEnv() {
	fmt.Println("Example 7: Using Environment Variables")
	fmt.Println("---------------------------------------")

	// Set environment variables first:
	// export MOTADATA_BASE_URL="https://your-server.motadata.com"
	// export MOTADATA_API_KEY="your-api-key"

	client, err := motadata.NewClientFromEnv()
	if err != nil {
		log.Printf("Error creating client: %v\n", err)
		return
	}

	input := &motadata.CreateRequestInput{
		Subject:        "Test Request",
		RequesterEmail: "user@example.com",
		PriorityName:   motadata.PriorityLow,
	}

	request, err := client.CreateRequest(input)
	if err != nil {
		log.Printf("Error creating request: %v\n", err)
		return
	}

	fmt.Printf("✓ Created request: %s\n", request.Name)
	fmt.Println()
}

// Example 8: Custom Fields
func example8CustomFields() {
	fmt.Println("Example 8: Custom Fields")
	fmt.Println("------------------------")

	client, err := motadata.NewClient(
		"https://your-server.motadata.com",
		motadata.WithAPIKey("your-api-key"),
	)
	if err != nil {
		log.Fatal(err)
	}

	input := &motadata.CreateRequestInput{
		Subject:        "Custom Field Example",
		RequesterEmail: "user@example.com",
		PriorityName:   motadata.PriorityMedium,
		CustomField: map[string]interface{}{
			"Project Code":        "PROJ-2024-001",
			"Cost Center":         "IT-1000",
			"Approval Status":     "Pending",
			"Expected Resolution": "2024-03-01",
		},
	}

	request, err := client.CreateRequest(input)
	if err != nil {
		log.Printf("Error creating request: %v\n", err)
		return
	}

	fmt.Printf("✓ Created request with custom fields: %s\n", request.Name)
	fmt.Println()
}

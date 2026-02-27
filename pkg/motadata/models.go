package motadata

import "time"

// Request represents a service request in MotaData
type Request struct {
	ID                  int                    `json:"id,omitempty"`
	Name                string                 `json:"name,omitempty"`
	Subject             string                 `json:"subject"`
	RequesterEmail      string                 `json:"requesterEmail"`
	RequesterName       string                 `json:"requesterName,omitempty"`
	Description         string                 `json:"description,omitempty"`
	CategoryName        string                 `json:"categoryName,omitempty"`
	PriorityName        string                 `json:"priorityName,omitempty"`
	UrgencyName         string                 `json:"urgencyName,omitempty"`
	ImpactName          string                 `json:"impactName,omitempty"`
	StatusName          string                 `json:"statusName,omitempty"`
	DepartmentName      string                 `json:"departmentName,omitempty"`
	LocationName        string                 `json:"locationName,omitempty"`
	SupportLevel        string                 `json:"supportLevel,omitempty"`
	AssigneeEmail       string                 `json:"assigneeEmail,omitempty"`
	TechnicianGroupName string                 `json:"technicianGroupName,omitempty"`
	Source              string                 `json:"source,omitempty"`
	Spam                bool                   `json:"spam"`
	Tags                []string               `json:"tags,omitempty"`
	CCEmailSet          []string               `json:"ccEmailSet,omitempty"`
	FileAttachments     []Attachment           `json:"fileAttachments,omitempty"`
	LinkAssetIds        []AssetLink            `json:"linkAssetIds,omitempty"`
	LinkCiIds           []CILink               `json:"linkCiIds,omitempty"`
	CustomField         map[string]interface{} `json:"customField,omitempty"`
	CreatedTime         int64                  `json:"createdTime,omitempty"`
	UpdatedTime         int64                  `json:"updatedTime,omitempty"`
	CreatedByName       string                 `json:"createdByName,omitempty"`
}

// Attachment represents a file attachment
type Attachment struct {
	RefFileName string `json:"refFileName"`
	RealName    string `json:"realName"`
}

// AssetLink represents a linked asset
type AssetLink struct {
	AssetID    int    `json:"assetId"`
	AssetModel string `json:"assetModel"`
}

// CILink represents a linked configuration item
type CILink struct {
	CiID    int    `json:"ciId"`
	CiModel string `json:"ciModel"`
}

// CreateRequestInput represents input for creating a request
type CreateRequestInput struct {
	Subject         string                 `json:"subject"`
	RequesterEmail  string                 `json:"requesterEmail"`
	Description     string                 `json:"description,omitempty"`
	CategoryName    string                 `json:"categoryName,omitempty"`
	PriorityName    string                 `json:"priorityName,omitempty"`
	UrgencyName     string                 `json:"urgencyName,omitempty"`
	ImpactName      string                 `json:"impactName,omitempty"`
	StatusName      string                 `json:"statusName,omitempty"`
	DepartmentName  string                 `json:"departmentName,omitempty"`
	LocationName    string                 `json:"locationName,omitempty"`
	SupportLevel    string                 `json:"supportLevel,omitempty"`
	Tags            []string               `json:"tags,omitempty"`
	CCEmailSet      []string               `json:"ccEmailSet,omitempty"`
	FileAttachments []Attachment           `json:"fileAttachments,omitempty"`
	LinkAssetIds    []AssetLink            `json:"linkAssetIds,omitempty"`
	LinkCiIds       []CILink               `json:"linkCiIds,omitempty"`
	CustomField     map[string]interface{} `json:"customField,omitempty"`
	Spam            bool                   `json:"spam"`
}

// UpdateRequestInput represents input for updating a request
type UpdateRequestInput struct {
	Subject             string                 `json:"subject,omitempty"`
	CategoryName        string                 `json:"categoryName,omitempty"`
	PriorityName        string                 `json:"priorityName,omitempty"`
	UrgencyName         string                 `json:"urgencyName,omitempty"`
	ImpactName          string                 `json:"impactName,omitempty"`
	StatusName          string                 `json:"statusName,omitempty"`
	DepartmentName      string                 `json:"departmentName,omitempty"`
	LocationName        string                 `json:"locationName,omitempty"`
	SupportLevel        string                 `json:"supportLevel,omitempty"`
	AssigneeEmail       string                 `json:"assigneeEmail,omitempty"`
	TechnicianGroupName string                 `json:"technicianGroupName,omitempty"`
	Tags                []string               `json:"tags,omitempty"`
	CCEmailSet          []string               `json:"ccEmailSet,omitempty"`
	FileAttachments     []Attachment           `json:"fileAttachments,omitempty"`
	CustomField         map[string]interface{} `json:"customField,omitempty"`
	Spam                *bool                  `json:"spam,omitempty"`
}

// SearchFilter represents filters for searching requests
type SearchFilter struct {
	StatusName     string   `json:"statusName,omitempty"`
	PriorityName   string   `json:"priorityName,omitempty"`
	UrgencyName    string   `json:"urgencyName,omitempty"`
	CategoryName   string   `json:"categoryName,omitempty"`
	AssigneeEmail  string   `json:"assigneeEmail,omitempty"`
	RequesterEmail string   `json:"requesterEmail,omitempty"`
	DepartmentName string   `json:"departmentName,omitempty"`
	CreatedAfter   int64    `json:"createdAfter,omitempty"`
	CreatedBefore  int64    `json:"createdBefore,omitempty"`
	Tags           []string `json:"tags,omitempty"`
}

// TokenResponse represents the OAuth token response
type TokenResponse struct {
	AccessToken string `json:"access_token"`
	TokenType   string `json:"token_type"`
	ExpiresIn   int    `json:"expires_in"`
	Scope       string `json:"scope"`
}

// UploadFileResponse represents the file upload response
type UploadFileResponse struct {
	RefFileName string `json:"refFileName"`
	RealName    string `json:"realName"`
	Name        string `json:"name"`
}

// WebhookEvent represents a webhook event
type WebhookEvent struct {
	EventType   string                 `json:"eventType"`
	RequestID   int                    `json:"requestId"`
	RequestName string                 `json:"requestName"`
	Data        map[string]interface{} `json:"data"`
	Timestamp   int64                  `json:"timestamp"`
}

// WebhookHandler is a function that handles webhook events
type WebhookHandler func(event *WebhookEvent) error

// Priority constants
const (
	PriorityLow    = "Low"
	PriorityMedium = "Medium"
	PriorityHigh   = "High"
	PriorityUrgent = "Urgent"
)

// Status constants
const (
	StatusOpen       = "Open"
	StatusInProgress = "In Progress"
	StatusPending    = "Pending"
	StatusResolved   = "Resolved"
	StatusClosed     = "Closed"
)

// Impact constants
const (
	ImpactLow          = "Low"
	ImpactOnUser       = "On User"
	ImpactOnDepartment = "On Department"
	ImpactOnBusiness   = "On Business"
)

// Support level constants
const (
	SupportLevelTier1 = "Tier1"
	SupportLevelTier2 = "Tier2"
	SupportLevelTier3 = "Tier3"
	SupportLevelTier4 = "Tier4"
)

// GetCreatedTime returns created time as time.Time
func (r *Request) GetCreatedTime() time.Time {
	return time.Unix(r.CreatedTime/1000, 0)
}

// GetUpdatedTime returns updated time as time.Time
func (r *Request) GetUpdatedTime() time.Time {
	return time.Unix(r.UpdatedTime/1000, 0)
}

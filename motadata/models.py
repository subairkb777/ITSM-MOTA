"""
Data models for MotaData API.
"""

from typing import Any, Dict, List, Optional
from dataclasses import dataclass, asdict


@dataclass
class Attachment:
    """Represents a file attachment."""
    
    ref_file_name: str
    real_name: str
    
    def to_dict(self) -> Dict[str, str]:
        """Convert to dictionary."""
        return {
            "refFileName": self.ref_file_name,
            "realName": self.real_name
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, str]) -> "Attachment":
        """Create from dictionary."""
        return cls(
            ref_file_name=data.get("refFileName", ""),
            real_name=data.get("realName", "")
        )


@dataclass
class AssetLink:
    """Represents an asset link."""
    
    asset_id: int
    asset_model: str
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "assetId": self.asset_id,
            "assetModel": self.asset_model
        }


@dataclass
class CILink:
    """Represents a CI (Configuration Item) link."""
    
    ci_id: int
    ci_model: str
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "ciId": self.ci_id,
            "ciModel": self.ci_model
        }


@dataclass
class Request:
    """Represents a service request."""
    
    subject: str
    requester_email: str
    id: Optional[int] = None
    name: Optional[str] = None
    description: Optional[str] = None
    category_name: Optional[str] = None
    priority_name: Optional[str] = None
    urgency_name: Optional[str] = None
    impact_name: Optional[str] = None
    status_name: Optional[str] = None
    department_name: Optional[str] = None
    location_name: Optional[str] = None
    support_level: Optional[str] = None
    assignee_email: Optional[str] = None
    technician_group_name: Optional[str] = None
    source: Optional[str] = None
    spam: bool = False
    tags: Optional[List[str]] = None
    cc_email_set: Optional[List[str]] = None
    file_attachments: Optional[List[Dict[str, str]]] = None
    link_asset_ids: Optional[List[Dict[str, Any]]] = None
    link_ci_ids: Optional[List[Dict[str, Any]]] = None
    custom_field: Optional[Dict[str, Any]] = None
    created_time: Optional[int] = None
    updated_time: Optional[int] = None
    requester_name: Optional[str] = None
    created_by_name: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for API requests."""
        data = {}
        
        # Required fields
        data["subject"] = self.subject
        data["requesterEmail"] = self.requester_email
        
        # Optional fields
        if self.description is not None:
            data["description"] = self.description
        if self.category_name is not None:
            data["categoryName"] = self.category_name
        if self.priority_name is not None:
            data["priorityName"] = self.priority_name
        if self.urgency_name is not None:
            data["urgencyName"] = self.urgency_name
        if self.impact_name is not None:
            data["impactName"] = self.impact_name
        if self.status_name is not None:
            data["statusName"] = self.status_name
        if self.department_name is not None:
            data["departmentName"] = self.department_name
        if self.location_name is not None:
            data["locationName"] = self.location_name
        if self.support_level is not None:
            data["supportLevel"] = self.support_level
        if self.assignee_email is not None:
            data["assigneeEmail"] = self.assignee_email
        if self.technician_group_name is not None:
            data["technicianGroupName"] = self.technician_group_name
        if self.source is not None:
            data["source"] = self.source
        if self.tags:
            data["tags"] = self.tags
        if self.cc_email_set:
            data["ccEmailSet"] = self.cc_email_set
        if self.file_attachments:
            data["fileAttachments"] = self.file_attachments
        if self.link_asset_ids:
            data["linkAssetIds"] = self.link_asset_ids
        if self.link_ci_ids:
            data["linkCiIds"] = self.link_ci_ids
        if self.custom_field:
            data["customField"] = self.custom_field
        
        data["spam"] = self.spam
        
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Request":
        """Create from dictionary."""
        return cls(
            id=data.get("id"),
            name=data.get("name"),
            subject=data.get("subject", ""),
            requester_email=data.get("requesterEmail", ""),
            requester_name=data.get("requesterName"),
            description=data.get("description"),
            category_name=data.get("categoryName"),
            priority_name=data.get("priorityName"),
            urgency_name=data.get("urgencyName"),
            impact_name=data.get("impactName"),
            status_name=data.get("statusName"),
            department_name=data.get("departmentName"),
            location_name=data.get("locationName"),
            support_level=data.get("supportLevel"),
            assignee_email=data.get("assigneeEmail"),
            technician_group_name=data.get("technicianGroupName"),
            source=data.get("source"),
            spam=data.get("spam", False),
            tags=data.get("tags", []),
            cc_email_set=data.get("ccEmailSet", []),
            file_attachments=data.get("fileAttachments"),
            link_asset_ids=data.get("linkAssetIds"),
            link_ci_ids=data.get("linkCiIds"),
            custom_field=data.get("customField"),
            created_time=data.get("createdTime"),
            updated_time=data.get("updatedTime"),
            created_by_name=data.get("createdByName")
        )


@dataclass
class SearchFilter:
    """Represents search filters for requests."""
    
    status_name: Optional[str] = None
    priority_name: Optional[str] = None
    urgency_name: Optional[str] = None
    category_name: Optional[str] = None
    assignee_email: Optional[str] = None
    requester_email: Optional[str] = None
    department_name: Optional[str] = None
    created_after: Optional[int] = None
    created_before: Optional[int] = None
    tags: Optional[List[str]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for API requests."""
        data = {}
        
        if self.status_name is not None:
            data["statusName"] = self.status_name
        if self.priority_name is not None:
            data["priorityName"] = self.priority_name
        if self.urgency_name is not None:
            data["urgencyName"] = self.urgency_name
        if self.category_name is not None:
            data["categoryName"] = self.category_name
        if self.assignee_email is not None:
            data["assigneeEmail"] = self.assignee_email
        if self.requester_email is not None:
            data["requesterEmail"] = self.requester_email
        if self.department_name is not None:
            data["departmentName"] = self.department_name
        if self.created_after is not None:
            data["createdAfter"] = self.created_after
        if self.created_before is not None:
            data["createdBefore"] = self.created_before
        if self.tags:
            data["tags"] = self.tags
        
        return data

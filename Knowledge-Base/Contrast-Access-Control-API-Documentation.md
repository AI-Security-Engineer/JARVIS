# Contrast Security Access Control API Documentation

**Created:** January 08, 2026
**Sources:**
- **Official API Documentation:** https://api.contrastsecurity.com/access-control/v4
- **Contrast Documentation:** https://docs.contrastsecurity.com/en/access-control.html
**API Version:** v4 (v20240613)
**OpenAPI Spec:** `Projects/Contrast-Security-Reports/access-control-v4.yaml`
**Last Updated:** 2026-01-09

---

## Overview

The Contrast Security Access Control API provides role-based access control (RBAC) management for hosted customers. This API enables programmatic management of users, roles, resource groups, and user access groups.

### Important Notes

- **Hosted Customers Only:** This feature is supported for hosted customers only and is in preview mode
- **Permission Required:** Requires `PLATFORM_ORG_MANAGE` permission
- **Organization Administrator:** Web interface access requires Organization Administrator or Organization Admin role
- **API Access:** API access requires `PLATFORM_ORG_MANAGE` permission

**Reference:** [Contrast Security - Role-based access control](https://docs.contrastsecurity.com/en/access-control.html)

---

## API Base URL

**Base URL Pattern:**
```
https://{baseUrl}/api/v4/organizations/{organizationId}
```

**Example:**
```
https://cs001.contrastsecurity.com/api/v4/organizations/3066e389-1fdb-4019-b436-e782842f6b05
```

---

## Authentication

### Required Headers

| Header | Description | Example |
|--------|-------------|---------|
| `API-Key` | Organization API key | `m64hdaQTBF77O1QIsflZ9rR7aHMr3y3n` |
| `Authorization` | Basic Auth with username:service_key | `Basic <base64(username:service_key)>` |
| `Content-Type` | Request content type | `application/json` |
| `Accept` | Response content type | `application/json` |

### Authentication Format

```python
import base64

username = "augustine.jolliffe@candescent.com"
service_key = "${CONTRAST_SERVICE_KEY}"  # from credentials.env
api_key = "${CONTRAST_API_KEY}"  # from credentials.env

# Generate Basic Auth header
credentials = f"{username}:{service_key}"
auth_header = f"Basic {base64.b64encode(credentials.encode()).decode()}"

headers = {
    "API-Key": api_key,
    "Authorization": auth_header,
    "Content-Type": "application/json",
    "Accept": "application/json"
}
```

---

## Access Control Components

### 1. Resource Groups

**Purpose:** Determine which applications, SCA project groups, and scan projects users can access

**Endpoints:**
- `GET /api/v4/organizations/{organizationId}/resource-groups` - Find resource groups
- `POST /api/v4/organizations/{organizationId}/resource-groups` - Create resource group
- `GET /api/v4/organizations/{organizationId}/resource-groups/{resourceGroupId}` - Get resource group
- `PUT /api/v4/organizations/{organizationId}/resource-groups/{resourceGroupId}` - Update resource group
- `DELETE /api/v4/organizations/{organizationId}/resource-groups/{resourceGroupId}` - Delete resource group

**Resource Types:**
- `APPLICATION` - Assess applications
- `PROJECT` - Scan projects
- `SCA_PROJECT_GROUP` - SCA project groups
- `EXCLUSIONS` - Protect exclusions
- `SENSITIVE_DATA` - Protect sensitive data
- `FUNCTION` - Serverless functions

---

### 2. Roles

**Purpose:** Define the actions that users have permissions to perform

**Endpoints:**
- `GET /api/v4/organizations/{organizationId}/roles` - Find roles
- `POST /api/v4/organizations/{organizationId}/roles` - Create role
- `GET /api/v4/organizations/{organizationId}/roles/{roleId}` - Get role
- `PUT /api/v4/organizations/{organizationId}/roles/{roleId}` - Update role
- `DELETE /api/v4/organizations/{organizationId}/roles/{roleId}` - Delete role

**Available Actions:**
- `APPLICATION_VIEW` - View applications
- `APPLICATION_EDIT` - Edit applications
- `APPLICATION_ADMIN` - Administer applications
- `SAST_PROJECT_VIEW` - View scan projects
- `SAST_PROJECT_EDIT` - Edit scan projects
- `SAST_PROJECT_MANAGE` - Manage scan projects
- `PLATFORM_ORG_MANAGE` - Manage organization (required for Access Control API)
- `VIEW_AUDIT_LOGS` - View audit logs
- And 40+ more actions (see OpenAPI spec)

---

### 3. User Access Groups

**Purpose:** Assign roles to users

**Endpoints:**
- `GET /api/v4/organizations/{organizationId}/user-access-groups` - Find user access groups
- `POST /api/v4/organizations/{organizationId}/user-access-groups` - Create user access group
- `GET /api/v4/organizations/{organizationId}/user-access-groups/{userAccessGroupId}` - Get user access group
- `PUT /api/v4/organizations/{organizationId}/user-access-groups/{userAccessGroupId}` - Update user access group
- `DELETE /api/v4/organizations/{organizationId}/user-access-groups/{userAccessGroupId}` - Delete user access group

---

### 4. Users

**Purpose:** Manage Contrast users and their access

**Endpoints:**
- `GET /api/v4/organizations/{organizationId}/users` - Find users
- `POST /api/v4/organizations/{organizationId}/users` - Create user
- `GET /api/v4/organizations/{organizationId}/users/{userId}` - Get user by ID
- `GET /api/v4/organizations/{organizationId}/users/{username}` - Get user by username
- `PUT /api/v4/organizations/{organizationId}/users/{userId}` - Update user by ID
- `PUT /api/v4/organizations/{organizationId}/users/{username}` - Update user by username
- `DELETE /api/v4/organizations/{organizationId}/users/{userId}` - Delete user by ID
- `DELETE /api/v4/organizations/{organizationId}/users/{username}` - Delete user by username
- `PUT /api/v4/organizations/{organizationId}/users/{userId}/status` - Update user status

---

## User Management

### Create User

**Endpoint:** `POST /api/v4/organizations/{organizationId}/users`

**Request Body (CreateUserRequest):**
```json
{
  "firstName": "Saurabh",
  "lastName": "Kumar Rai",
  "username": "SaurabhKumar.Rai@candescent.com",
  "dateTimePreferences": {
    "dateFormat": "MM/dd/yyyy",
    "timeFormat": "12",
    "timeZone": "America/Los_Angeles"
  },
  "enabled": true,
  "apiOnly": false,
  "userAccessGroupMembership": [
    {
      "userAccessGroupId": "uuid-of-access-group"
    }
  ],
  "role": "view"
}
```

**Required Fields:**
- `firstName` - User first name
- `lastName` - User last name
- `username` - User email address (must be unique)
- `dateTimePreferences` - Date/time format preferences
- `enabled` - Whether user is enabled
- `apiOnly` - If true, user can only access API (no UI access)

**Optional Fields:**
- `userAccessGroupMembership` - Array of user access group IDs
- `role` - EAC organization role (view, edit, rules_admin, admin)

**Response Codes:**
- `200` - User already exists
- `201` - User created
- `400` - Invalid request
- `401` - Unauthorized
- `403` - Forbidden (missing PLATFORM_ORG_MANAGE permission)
- `404` - User access group does not exist
- `409` - Username already in use

---

### Find Users

**Endpoint:** `GET /api/v4/organizations/{organizationId}/users`

**Query Parameters:**
- `pageable` - Pagination (page, size, sort)
- `query` - Search term to filter users by name

**Example:**
```
GET /api/v4/organizations/{orgId}/users?query=Saurabh&pageable.page=1&pageable.size=10
```

---

### Get User by Username

**Endpoint:** `GET /api/v4/organizations/{organizationId}/users/{username}`

**Example:**
```
GET /api/v4/organizations/{orgId}/users/augustine.jolliffe@candescent.com
```

**Response (UserResponse):**
```json
{
  "userId": "uuid",
  "username": "augustine.jolliffe@candescent.com",
  "organizationId": "uuid",
  "firstName": "Augustine",
  "lastName": "Jolliffe",
  "status": "ACTIVE",
  "type": "STANDARD",
  "dateTimePreferences": {...},
  "auditDates": {
    "lastLoginTime": "2026-01-08T...",
    "creationDate": "2025-01-01T..."
  },
  "userAccessGroupMembership": [...]
}
```

---

### Update User Status

**Endpoint:** `PUT /api/v4/organizations/{organizationId}/users/{userId}/status`

**Request Body:**
```json
{
  "status": "ACTIVE"  // or "LOCKED"
}
```

**Status Values:**
- `ACTIVE` - User can login and access API
- `LOCKED` - User cannot login to UI or access API
- `INACTIVE` - User is inactive
- `WAITING_ACTIVATION` - User waiting for activation

---

## Authorization Queries

### Find Access for a User

**Endpoint:** `GET /api/v4/organizations/{organizationId}/access-control-query/users/{userId}`

**Purpose:** Find the list of actions a user can perform

**Response:** List of authorization results showing:
- User access groups
- Roles assigned
- Resource groups
- Actions permitted

---

## Naming Standards

**Requirements:**
- Names can contain up to 50 alphanumeric characters
- Descriptions can contain up to 1,024 characters
- Special characters and spaces allowed
- Names are case-insensitive
- Names must be unique within organization

**Example:**
- Resource Group: "Ecommerce Applications"
- Role: "Ecommerce Developer"
- User Access Group: "Ecommerce Team"

---

## Integration with JARVIS Framework

### Script Location

**User Management Script:** `scripts/add_contrast_user.py`

**Features:**
- Create users via Access Control API v4
- Verify current user access level
- List all users in organization
- Update user status
- Add users to access groups

### Usage Example

```bash
# Verify access and list users
python3 scripts/add_contrast_user.py --verify-access --list-users

# Create new user
python3 scripts/add_contrast_user.py \
  --email "SaurabhKumar.Rai@candescent.com" \
  --first-name "Saurabh" \
  --last-name "Kumar Rai" \
  --access-group "basic"
```

---

## Permission Requirements

### PLATFORM_ORG_MANAGE Permission

**Required For:**
- All Access Control API endpoints
- User management operations
- Role management
- Resource group management
- User access group management

**How to Verify:**
1. Check user's roles in Contrast UI
2. Verify user has Organization Administrator role
3. Test API access with authorization query endpoint

---

## Error Handling

### Common Errors

| Status | Error | Cause | Solution |
|--------|-------|-------|----------|
| 401 | Unauthorized | Invalid credentials | Verify API key and service key |
| 403 | Forbidden | Missing PLATFORM_ORG_MANAGE permission | User needs Organization Admin role |
| 404 | Not Found | Resource doesn't exist | Verify resource ID/username |
| 409 | Conflict | Name already in use | Use different name |

---

## Best Practices

### 1. User Creation Workflow

```
1. Verify PLATFORM_ORG_MANAGE permission
2. Identify appropriate user access group
3. Create user with required fields
4. Add user to access groups
5. Verify user creation
6. Send activation email (automatic)
```

### 2. Access Control Setup

```
1. Create resource groups (applications, projects)
2. Create roles with appropriate actions
3. Create user access groups
4. Assign roles to user access groups
5. Assign resource groups to roles
6. Add users to user access groups
```

### 3. Naming Convention

```
Resource Group: "{Team/Project} Applications"
Role: "{Team/Project} {Role Type}"
User Access Group: "{Team/Project} Team"

Example:
- Resource Group: "Ecommerce Applications"
- Role: "Ecommerce Developer"
- User Access Group: "Ecommerce Team"
```

---

## Related Documentation

- **Official API Documentation (Interactive):** https://api.contrastsecurity.com/access-control/v4
- **Contrast Documentation:** https://docs.contrastsecurity.com/en/access-control.html
- **OpenAPI Spec:** `Projects/Contrast-Security-Reports/access-control-v4.yaml`
- **MCP Server Docs:** `Knowledge-Base/Contrast-Security-API-Documentation.md`
- **PAI Context:** `Integrations/PAI/Context/Work/contrast-security.md`

---

## API Endpoints Summary

### Users
- `GET /users` - Find users
- `POST /users` - Create user
- `GET /users/{userId}` - Get user by ID
- `GET /users/{username}` - Get user by username
- `PUT /users/{userId}` - Update user by ID
- `PUT /users/{username}` - Update user by username
- `DELETE /users/{userId}` - Delete user by ID
- `DELETE /users/{username}` - Delete user by username
- `PUT /users/{userId}/status` - Update user status

### User Access Groups
- `GET /user-access-groups` - Find user access groups
- `POST /user-access-groups` - Create user access group
- `GET /user-access-groups/{id}` - Get user access group
- `PUT /user-access-groups/{id}` - Update user access group
- `DELETE /user-access-groups/{id}` - Delete user access group

### Roles
- `GET /roles` - Find roles
- `POST /roles` - Create role
- `GET /roles/{id}` - Get role
- `PUT /roles/{id}` - Update role
- `DELETE /roles/{id}` - Delete role

### Resource Groups
- `GET /resource-groups` - Find resource groups
- `POST /resource-groups` - Create resource group
- `GET /resource-groups/{id}` - Get resource group
- `PUT /resource-groups/{id}` - Update resource group
- `DELETE /resource-groups/{id}` - Delete resource group

### Authorization
- `GET /access-control-query/users/{userId}` - Find access for user
- `GET /access-control-query/resources/{resourceId}` - Resource access
- `GET /access-control-query/resources/{resourceId}/users/{userId}` - User access for resource

---

**Last Updated:** January 08, 2026
**API Version:** v4 (v20240613)
**Maintained By:** JARVIS Framework

variable "proxmox_endpoint" {
  description = "ProxMox API endpoint URL"
  type        = string
  default     = "https://10.20.30.207:8006"
}

variable "proxmox_api_token" {
  description = "ProxMox API token (format: USER@REALM!TOKENID=SECRET)"
  type        = string
  sensitive   = true
}

variable "ssh_public_key" {
  description = "SSH public key to inject into VMs"
  type        = string
  default     = "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIOuGu/MMFwo78zyFUkmLvfXLX06RTlPQRuu8K+XbRj/5 jarvis-cluster@SIGIL"
}

variable "default_storage" {
  description = "Default storage pool for VM disks"
  type        = string
  default     = "local-lvm"
}

variable "iso_storage" {
  description = "Storage pool containing ISO images"
  type        = string
  default     = "local"
}

variable "ubuntu_iso" {
  description = "Ubuntu 24.04 ISO filename in iso_storage"
  type        = string
  default     = "ubuntu-24.04.2-live-server-amd64.iso"
}

variable "vm_user" {
  description = "Default user for provisioned VMs"
  type        = string
  default     = "augustine"
}

variable "vm_password" {
  description = "Default password for provisioned VMs (change after first boot)"
  type        = string
  sensitive   = true
  default     = ""
}

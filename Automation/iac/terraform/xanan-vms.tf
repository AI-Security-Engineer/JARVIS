# Xanan GPU VMs for vLLM inference
# Each VM gets one RTX 3060 via VFIO passthrough
# Prerequisites: IOMMU enabled, VFIO configured on Xanan host
# (see scripts/install-nvidia-xanan.sh --passthrough)

resource "proxmox_virtual_environment_vm" "vllm_anthropic" {
  name      = "vllm-anthropic"
  node_name = "Xanan"
  vm_id     = 101

  description = "vLLM Anthropic-compatible inference (RTX 3060 #0)"
  tags        = ["jarvis", "vllm", "gpu", "inference"]

  machine = "q35"
  bios    = "ovmf"

  cpu {
    cores   = 4
    sockets = 1
    type    = "host"
  }

  memory {
    dedicated = 32768 # 32GB
  }

  disk {
    datastore_id = var.default_storage
    file_format  = "raw"
    interface    = "scsi0"
    size         = 100
  }

  cdrom {
    enabled   = true
    file_id   = "${var.iso_storage}:iso/${var.ubuntu_iso}"
    interface = "ide2"
  }

  # RTX 3060 #0 (PCI 02:00.0) passthrough
  hostpci {
    device = "hostpci0"
    id     = "02:00"
    pcie   = true
  }

  network_device {
    bridge = "vmbr0"
    model  = "virtio"
  }

  operating_system {
    type = "l26"
  }

  initialization {
    user_account {
      username = var.vm_user
      password = var.vm_password
      keys     = [var.ssh_public_key]
    }

    ip_config {
      ipv4 {
        address = "dhcp"
      }
    }
  }

  lifecycle {
    ignore_changes = [cdrom]
  }
}

resource "proxmox_virtual_environment_vm" "vllm_openai" {
  name      = "vllm-openai"
  node_name = "Xanan"
  vm_id     = 102

  description = "vLLM OpenAI-compatible inference (RTX 3060 #1)"
  tags        = ["jarvis", "vllm", "gpu", "inference"]

  machine = "q35"
  bios    = "ovmf"

  cpu {
    cores   = 4
    sockets = 1
    type    = "host"
  }

  memory {
    dedicated = 32768
  }

  disk {
    datastore_id = var.default_storage
    file_format  = "raw"
    interface    = "scsi0"
    size         = 100
  }

  cdrom {
    enabled   = true
    file_id   = "${var.iso_storage}:iso/${var.ubuntu_iso}"
    interface = "ide2"
  }

  # RTX 3060 #1 (PCI 03:00.0) passthrough
  hostpci {
    device = "hostpci0"
    id     = "03:00"
    pcie   = true
  }

  network_device {
    bridge = "vmbr0"
    model  = "virtio"
  }

  operating_system {
    type = "l26"
  }

  initialization {
    user_account {
      username = var.vm_user
      password = var.vm_password
      keys     = [var.ssh_public_key]
    }

    ip_config {
      ipv4 {
        address = "dhcp"
      }
    }
  }

  lifecycle {
    ignore_changes = [cdrom]
  }
}

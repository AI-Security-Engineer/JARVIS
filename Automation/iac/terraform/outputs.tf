output "vllm_anthropic_vmid" {
  description = "VMID for vLLM Anthropic inference VM"
  value       = proxmox_virtual_environment_vm.vllm_anthropic.vm_id
}

output "vllm_openai_vmid" {
  description = "VMID for vLLM OpenAI inference VM"
  value       = proxmox_virtual_environment_vm.vllm_openai.vm_id
}

output "vllm_anthropic_ip" {
  description = "IP address of vLLM Anthropic VM (available after DHCP assignment)"
  value       = try(proxmox_virtual_environment_vm.vllm_anthropic.ipv4_addresses[1][0], "pending-dhcp")
}

output "vllm_openai_ip" {
  description = "IP address of vLLM OpenAI VM (available after DHCP assignment)"
  value       = try(proxmox_virtual_environment_vm.vllm_openai.ipv4_addresses[1][0], "pending-dhcp")
}

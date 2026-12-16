package com.bank.agent.controller;

import com.bank.agent.security.KillSwitch;
import com.bank.agent.security.KillSwitch.KillSwitchStatus;
import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

/**
 * Operator endpoints for the kill switch.
 * Reference: Implementation & Operations, IMP-10 (Kill Switches), IMP-20 (Runbooks)
 *
 * SKETCH: these endpoints have no authentication in the companion code. In a
 * real deployment put them behind strong operator authentication and
 * authorisation, and record every call in the audit log. Activation needs a
 * reason; deactivation also needs the approver and an approval reference.
 */
@RestController
@RequestMapping("/admin/killswitch")
public class KillSwitchController {

    private final KillSwitch killSwitch;

    public KillSwitchController(KillSwitch killSwitch) {
        this.killSwitch = killSwitch;
    }

    @GetMapping
    public KillSwitchStatus status() {
        return killSwitch.getStatus();
    }

    @PostMapping("/global")
    public ResponseEntity<KillSwitchStatus> activateGlobal(@Valid @RequestBody Activation body) {
        killSwitch.activateGlobal(body.reason(), body.activatedBy());
        return ResponseEntity.ok(killSwitch.getStatus());
    }

    @DeleteMapping("/global")
    public ResponseEntity<KillSwitchStatus> deactivateGlobal(@Valid @RequestBody Deactivation body) {
        killSwitch.deactivateGlobal(body.describe(), body.approvedBy());
        return ResponseEntity.ok(killSwitch.getStatus());
    }

    @PostMapping("/agents/{agentId}")
    public ResponseEntity<KillSwitchStatus> activateAgent(
        @PathVariable String agentId, @Valid @RequestBody Activation body
    ) {
        killSwitch.activateForAgent(agentId, body.reason(), body.activatedBy());
        return ResponseEntity.ok(killSwitch.getStatus());
    }

    @DeleteMapping("/agents/{agentId}")
    public ResponseEntity<KillSwitchStatus> deactivateAgent(
        @PathVariable String agentId, @Valid @RequestBody Deactivation body
    ) {
        killSwitch.deactivateForAgent(agentId, body.describe(), body.approvedBy());
        return ResponseEntity.ok(killSwitch.getStatus());
    }

    public record Activation(@NotBlank String reason, @NotBlank String activatedBy) {}

    public record Deactivation(@NotBlank String reason, @NotBlank String approvedBy, @NotBlank String approvalRef) {
        String describe() {
            return reason + " (approval " + approvalRef + ")";
        }
    }
}

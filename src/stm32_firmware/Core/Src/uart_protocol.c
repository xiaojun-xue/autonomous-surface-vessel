#include "uart_protocol.h"
#include "main.h"
#include <string.h>

static uint32_t last_heartbeat_ms = 0;

void uart_protocol_init(void) {
    last_heartbeat_ms = HAL_GetTick();
}

uint8_t uart_compute_crc(const uint8_t* data, uint16_t len) {
    uint8_t crc = 0;
    for (uint16_t i = 0; i < len; i++) {
        crc ^= data[i];
    }
    return crc;
}

bool uart_validate_packet(const uint8_t* packet, uint16_t len) {
    if (len != PROTOCOL_PACKET_LEN) return false;

    // Check sync bytes
    if (packet[0] != PROTOCOL_SYNC_BYTE || packet[1] != PROTOCOL_SYNC_BYTE) {
        return false;
    }

    // Check CRC
    uint8_t expected_crc = uart_compute_crc(packet, len - 1);
    if (packet[len - 1] != expected_crc) {
        return false;
    }

    return true;
}

void uart_parse_command(const uint8_t* packet, motor_command_t* cmd) {
    // Extract sequence number (bytes 2-3, big-endian)
    cmd->sequence = (packet[2] << 8) | packet[3];

    // Extract emergency stop flag
    cmd->emergency_stop = (packet[4] != 0);

    // Extract thrust values (convert unsigned byte back to signed int8)
    cmd->t1_thrust = (int8_t)packet[5];
    cmd->t2_thrust = (int8_t)packet[6];
    cmd->t3_thrust = (int8_t)packet[7];

    // Update heartbeat timestamp
    last_heartbeat_ms = HAL_GetTick();
}

uint32_t get_last_heartbeat_ms(void) {
    return last_heartbeat_ms;
}

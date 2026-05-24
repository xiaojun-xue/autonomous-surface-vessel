#ifndef UART_PROTOCOL_H
#define UART_PROTOCOL_H

#include <stdint.h>
#include <stdbool.h>

// Protocol constants
#define PROTOCOL_SYNC_BYTE      0xAA
#define PROTOCOL_SYNC_LEN       2
#define PROTOCOL_HEADER_LEN     4  // SYNC(2) + SEQ(2)
#define PROTOCOL_PAYLOAD_LEN    4  // EMG(1) + T1(1) + T2(1) + T3(1)
#define PROTOCOL_CRC_LEN        1
#define PROTOCOL_PACKET_LEN     (PROTOCOL_HEADER_LEN + PROTOCOL_PAYLOAD_LEN + PROTOCOL_CRC_LEN)

// UART settings
#define UART_BAUDRATE           115200
#define HEARTBEAT_TIMEOUT_MS    3000  // 3 seconds

// Packet structure
typedef struct {
    uint16_t sequence;
    bool     emergency_stop;
    int8_t   t1_thrust;  // -128 to 127
    int8_t   t2_thrust;
    int8_t   t3_thrust;
} motor_command_t;

// Function prototypes
void uart_protocol_init(void);
bool uart_validate_packet(const uint8_t* packet, uint16_t len);
void uart_parse_command(const uint8_t* packet, motor_command_t* cmd);
uint8_t uart_compute_crc(const uint8_t* data, uint16_t len);
uint32_t get_last_heartbeat_ms(void);

#endif /* UART_PROTOCOL_H */

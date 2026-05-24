#include "sensor_acquisition.h"
#include <string.h>
#include <stdio.h>

static sensor_data_t sensor_data;

void sensor_acquisition_init(void) {
    memset(&sensor_data, 0, sizeof(sensor_data));
}

void sensor_read_all(void) {
    // TODO: Read ultrasonic sensors (JSN-SR04T) via GPIO trigger/echo
    // TODO: Read ToF sensors (VL53L1X) via I2C
    // For now, placeholder values
    for (int i = 0; i < 4; i++) {
        sensor_data.ultrasonic[i] = 0.0f;
    }
    for (int i = 0; i < 3; i++) {
        sensor_data.tof[i] = 0.0f;
    }
    sensor_data.valid_mask = 0x00;
}

sensor_data_t* sensor_get_data(void) {
    return &sensor_data;
}

void sensor_send_to_host(UART_HandleTypeDef* huart) {
    // Send sensor data as text: "S:U0,U1,U2,U3,T0,T1,T2,V\n"
    char buf[64];
    int len = snprintf(buf, sizeof(buf),
        "S:%.2f,%.2f,%.2f,%.2f,%.2f,%.2f,%.2f,%d\n",
        sensor_data.ultrasonic[0], sensor_data.ultrasonic[1],
        sensor_data.ultrasonic[2], sensor_data.ultrasonic[3],
        sensor_data.tof[0], sensor_data.tof[1], sensor_data.tof[2],
        sensor_data.valid_mask);

    HAL_UART_Transmit(huart, (uint8_t*)buf, len, 100);
}

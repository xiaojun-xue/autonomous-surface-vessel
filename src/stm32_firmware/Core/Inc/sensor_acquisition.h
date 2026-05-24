#ifndef SENSOR_ACQUISITION_H
#define SENSOR_ACQUISITION_H

#include <stdint.h>
#include "main.h"

// Sensor data structure
typedef struct {
    float ultrasonic[4];  // Front, Back, Left, Right (meters)
    float tof[3];         // Front, Left, Right (meters)
    uint8_t valid_mask;   // Bitmask of valid readings
} sensor_data_t;

void sensor_acquisition_init(void);
void sensor_read_all(void);
sensor_data_t* sensor_get_data(void);
void sensor_send_to_host(UART_HandleTypeDef* huart);

#endif /* SENSOR_ACQUISITION_H */

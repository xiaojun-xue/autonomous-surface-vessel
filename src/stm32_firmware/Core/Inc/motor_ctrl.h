#ifndef MOTOR_CTRL_H
#define MOTOR_CTRL_H

#include <stdint.h>

// PWM frequency for ESCs
#define ESC_PWM_FREQUENCY   490  // Hz (standard for hobbywing ESCs)

// Timer channels for 3 ESCs
#define T1_TIMER_CHANNEL    TIM_CHANNEL_1
#define T2_TIMER_CHANNEL    TIM_CHANNEL_2
#define T3_TIMER_CHANNEL    TIM_CHANNEL_3

void motor_ctrl_init(void);
void motor_set_thrust(uint8_t thruster_id, int8_t thrust_ratio);
void motor_stop_all(void);
void motor_update(void);

#endif /* MOTOR_CTRL_H */

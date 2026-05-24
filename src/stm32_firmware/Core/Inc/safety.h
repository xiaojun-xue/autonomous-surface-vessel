#ifndef SAFETY_H
#define SAFETY_H

#include <stdint.h>
#include <stdbool.h>

void safety_init(void);
void safety_check(void);
void safety_clear(void);
bool safety_is_emergency(void);

#endif /* SAFETY_H */

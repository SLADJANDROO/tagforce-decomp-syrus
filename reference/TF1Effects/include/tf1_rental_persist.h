#ifndef TF1_RENTAL_PERSIST_H
#define TF1_RENTAL_PERSIST_H
/* Optional, per-install custom-card password unlock persistence.
 * Never touches original SAVEDATA or native card-state layout. */
int tf1_rental_persist_restore(void);
int tf1_rental_persist_flush(void);
#endif

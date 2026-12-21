/* Group-1 trigger broker installation contract.
 * An unused producer intentionally returns 1 (no hook required).
 * An active producer must return 0 (hook installed). Negative is failure.
 */
#ifndef TF1_TRIGGER_READINESS_H
#define TF1_TRIGGER_READINESS_H
static inline int tf1_trigger_producer_ready(int install_status, unsigned candidates) {
    return candidates ? (install_status == 0) : (install_status == 1);
}
#endif

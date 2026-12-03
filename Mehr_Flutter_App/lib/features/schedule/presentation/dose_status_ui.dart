import '../../../core/widgets/status/status_kind.dart';
import '../data/dose.dart';

/// Maps the data layer's dose status to the shared UI status.
extension DoseStatusUi on DoseStatus {
  StatusKind get kind => switch (this) {
    DoseStatus.upcoming => StatusKind.upcoming,
    DoseStatus.due => StatusKind.due,
    DoseStatus.taken => StatusKind.taken,
    DoseStatus.missed => StatusKind.missed,
    DoseStatus.skipped => StatusKind.skipped,
  };
}

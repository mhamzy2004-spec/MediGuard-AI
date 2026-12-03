import 'package:material_ui/material_ui.dart';

import '../../../app/theme/app_icons.dart';
import '../../../app/theme/app_tokens.dart';

/// Every status the UI can show (doc/UI_DESIGN_SPEC.md §3). A status is
/// always rendered as colour + icon + label, never colour alone.
enum StatusKind {
  taken('Taken', AppIcons.taken),
  due('Due', AppIcons.due),
  upcoming('Upcoming', AppIcons.upcoming),
  missed('Missed', AppIcons.missed),
  skipped('Skipped', AppIcons.skipped),
  needsReview('Needs review', AppIcons.needsReview);

  const StatusKind(this.label, this.icon);

  final String label;
  final IconData icon;

  StatusColors colors(BuildContext context) {
    final t = context.tokens;
    return switch (this) {
      StatusKind.taken => t.taken,
      StatusKind.due || StatusKind.needsReview => t.due,
      StatusKind.upcoming => t.upcoming,
      StatusKind.missed => t.missed,
      StatusKind.skipped => t.skipped,
    };
  }
}

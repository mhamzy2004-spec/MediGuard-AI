import 'package:material_ui/material_ui.dart';

import '../../../../app/theme/app_icons.dart';

/// Parts of the day used to group the schedule (doc/UI_DESIGN_SPEC.md §9).
enum DayPart {
  morning('Morning', AppIcons.morning),
  afternoon('Afternoon', AppIcons.afternoon),
  evening('Evening', AppIcons.evening),
  night('Night', AppIcons.night);

  const DayPart(this.label, this.icon);

  final String label;
  final IconData icon;

  static DayPart of(DateTime time) => switch (time.hour) {
    >= 5 && < 12 => DayPart.morning,
    >= 12 && < 17 => DayPart.afternoon,
    >= 17 && < 21 => DayPart.evening,
    _ => DayPart.night,
  };
}

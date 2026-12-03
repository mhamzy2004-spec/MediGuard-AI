import 'package:intl/intl.dart';
import 'package:material_ui/material_ui.dart';

import 'clock.dart';

/// Display formats used across screens, so dates and times read the same
/// everywhere.
abstract final class Formatters {
  /// "1:00 PM" or "13:00", following the device's 24-hour setting.
  static String time(BuildContext context, DateTime value) =>
      MaterialLocalizations.of(context).formatTimeOfDay(
        TimeOfDay.fromDateTime(value),
        alwaysUse24HourFormat: MediaQuery.alwaysUse24HourFormatOf(context),
      );

  /// "Tuesday, 3 December"
  static String longDay(DateTime value) =>
      DateFormat('EEEE, d MMMM').format(value);

  /// "Thu, 3 Dec"
  static String shortDay(DateTime value) =>
      DateFormat('EEE, d MMM').format(value);

  /// "3 Dec"
  static String shortDate(DateTime value) => DateFormat('d MMM').format(value);

  /// "Tue"
  static String weekday(DateTime value) => DateFormat('EEE').format(value);

  /// "Today, 1:00 PM", "Yesterday, 9:00 AM" or "1 Dec, 9:00 AM".
  static String relative(BuildContext context, DateTime value, DateTime now) {
    final days = now.dateOnly.difference(value.dateOnly).inDays;
    final day = switch (days) {
      0 => 'Today',
      1 => 'Yesterday',
      _ => shortDate(value),
    };
    return '$day, ${time(context, value)}';
  }
}

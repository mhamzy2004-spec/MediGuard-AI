import 'package:flutter_riverpod/flutter_riverpod.dart';

/// Current time, injectable so dose statuses can be tested at a fixed time.
final clockProvider = Provider<DateTime Function()>((ref) => DateTime.now);

extension DateOnly on DateTime {
  DateTime get dateOnly => DateTime(year, month, day);

  bool isSameDay(DateTime other) =>
      year == other.year && month == other.month && day == other.day;
}

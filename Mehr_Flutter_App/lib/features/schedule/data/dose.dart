import 'package:flutter/foundation.dart';

/// Meal instruction as written on the prescription. Null means none given.
enum MealTiming {
  beforeMeal('Before a meal'),
  withMeal('With a meal'),
  afterMeal('After a meal');

  const MealTiming(this.label);

  final String label;
}

/// Statuses from doc/UI_DESIGN_SPEC.md §10: due is the window around the
/// scheduled time; missed is after it with no response.
enum DoseStatus { upcoming, due, taken, missed, skipped }

/// One scheduled dose of one medicine.
@immutable
class Dose {
  const Dose({
    required this.id,
    required this.medicine,
    required this.strength,
    required this.amount,
    required this.scheduledAt,
    required this.startDate,
    required this.status,
    this.endDate,
    this.meal,
    this.respondedAt,
    this.snoozedUntil,
  });

  final String id;

  /// Brand name, e.g. "Glucophage".
  final String medicine;

  /// e.g. "500 mg".
  final String strength;

  /// Prescribed amount per dose, e.g. "1 tablet".
  final String amount;
  final DateTime scheduledAt;
  final DateTime startDate;
  final DateTime? endDate;
  final MealTiming? meal;
  final DoseStatus status;
  final DateTime? respondedAt;
  final DateTime? snoozedUntil;

  String get title => '$medicine $strength';

  bool get isOpen =>
      status == DoseStatus.upcoming ||
      status == DoseStatus.due ||
      status == DoseStatus.missed;
}

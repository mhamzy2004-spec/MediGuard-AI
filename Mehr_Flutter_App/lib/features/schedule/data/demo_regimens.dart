import 'dose.dart';

/// A demo medicine plan: one medicine taken at fixed times each day.
class DemoRegimen {
  const DemoRegimen({
    required this.key,
    required this.medicine,
    required this.strength,
    required this.amount,
    required this.times,
    required this.startDaysAgo,
    this.durationDays,
    this.meal,
  });

  final String key;
  final String medicine;
  final String strength;
  final String amount;

  /// Times of day as (hour, minute).
  final List<(int, int)> times;
  final int startDaysAgo;
  final int? durationDays;
  final MealTiming? meal;
}

/// Sample plan built from medicines in the team dataset (PK-MED ids).
/// Brands, strengths and times are illustrative only, not medical advice.
const demoRegimens = [
  DemoRegimen(
    key: 'glucophage',
    medicine: 'Glucophage',
    strength: '500 mg',
    amount: '1 tablet',
    times: [(8, 0), (20, 0)],
    startDaysAgo: 20,
    durationDays: 90,
    meal: MealTiming.afterMeal,
  ),
  DemoRegimen(
    key: 'concor',
    medicine: 'Concor',
    strength: '5 mg',
    amount: '1 tablet',
    times: [(9, 0)],
    startDaysAgo: 40,
  ),
  DemoRegimen(
    key: 'norvasc',
    medicine: 'Norvasc',
    strength: '5 mg',
    amount: '1 tablet',
    times: [(14, 0)],
    startDaysAgo: 12,
    durationDays: 30,
  ),
  DemoRegimen(
    key: 'lipitor',
    medicine: 'Lipitor',
    strength: '10 mg',
    amount: '1 tablet',
    times: [(22, 0)],
    startDaysAgo: 30,
    meal: MealTiming.afterMeal,
  ),
];

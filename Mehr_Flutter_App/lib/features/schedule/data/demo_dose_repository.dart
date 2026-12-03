import '../../../core/utils/clock.dart';
import 'demo_regimens.dart';
import 'dose.dart';
import 'dose_repository.dart';

typedef _Response = ({
  DoseStatus? result,
  DateTime? at,
  DateTime? snoozedUntil,
});

/// In-memory doses built from [demoRegimens] (D-023). Responses live only on
/// this device until the backend can store them (G-02).
class DemoDoseRepository implements DoseRepository {
  DemoDoseRepository({required this._clock}) {
    _seedHistory();
  }

  /// A dose is "due" from 30 minutes before to 60 minutes after its time.
  static const dueFrom = Duration(minutes: 30);
  static const dueUntil = Duration(minutes: 60);

  final DateTime Function() _clock;
  final _responses = <String, _Response>{};

  static String idFor(DateTime day, String key, (int, int) time) {
    String two(int n) => n.toString().padLeft(2, '0');
    return '${day.year}${two(day.month)}${two(day.day)}_${key}_${two(time.$1)}${two(time.$2)}';
  }

  @override
  Future<List<Dose>> dosesOn(DateTime day) async => _dosesOn(day.dateOnly);

  @override
  Future<Dose> dose(String id) async {
    final day = DateTime.parse(id.substring(0, 8));
    return _dosesOn(day).firstWhere(
      (d) => d.id == id,
      orElse: () => throw StateError('No dose with id $id'),
    );
  }

  @override
  Future<Adherence> adherence({
    required DateTime from,
    required DateTime to,
  }) async {
    final now = _clock();
    var taken = 0, total = 0;
    for (
      var day = from.dateOnly;
      !day.isAfter(to.dateOnly);
      day = day.add(const Duration(days: 1))
    ) {
      for (final dose in _dosesOn(
        day,
      ).where((d) => d.scheduledAt.isBefore(now))) {
        total++;
        if (dose.status == DoseStatus.taken) taken++;
      }
    }
    return (taken: taken, total: total);
  }

  @override
  Future<void> markTaken(String id) async => _responses[id] = (
    result: DoseStatus.taken,
    at: _clock(),
    snoozedUntil: null,
  );

  @override
  Future<void> skip(String id) async => _responses[id] = (
    result: DoseStatus.skipped,
    at: _clock(),
    snoozedUntil: null,
  );

  @override
  Future<void> snooze(String id, Duration delay) async => _responses[id] = (
    result: null,
    at: null,
    snoozedUntil: _clock().add(delay),
  );

  @override
  Future<void> clearResponse(String id) async => _responses.remove(id);

  List<Dose> _dosesOn(DateTime day) {
    final today = _clock().dateOnly;
    final doses = <Dose>[];
    for (final r in demoRegimens) {
      final start = today.subtract(Duration(days: r.startDaysAgo));
      final end = r.durationDays == null
          ? null
          : start.add(Duration(days: r.durationDays! - 1));
      if (day.isBefore(start) || (end != null && day.isAfter(end))) continue;
      for (final time in r.times) {
        final id = idFor(day, r.key, time);
        final at = DateTime(day.year, day.month, day.day, time.$1, time.$2);
        final response = _responses[id];
        doses.add(
          Dose(
            id: id,
            medicine: r.medicine,
            strength: r.strength,
            amount: r.amount,
            scheduledAt: at,
            startDate: start,
            endDate: end,
            meal: r.meal,
            status: _status(at, response),
            respondedAt: response?.at,
            snoozedUntil: response?.snoozedUntil,
          ),
        );
      }
    }
    return doses..sort((a, b) => a.scheduledAt.compareTo(b.scheduledAt));
  }

  DoseStatus _status(DateTime at, _Response? response) {
    if (response?.result case final result?) return result;
    final now = _clock();
    final target = response?.snoozedUntil ?? at;
    if (now.isBefore(target.subtract(dueFrom))) return DoseStatus.upcoming;
    if (now.isAfter(target.add(dueUntil))) return DoseStatus.missed;
    return DoseStatus.due;
  }

  /// Two weeks of mostly-taken history, plus today's doses that are well
  /// past, so the dashboard and history look lived-in.
  void _seedHistory() {
    final now = _clock();
    for (var daysAgo = 0; daysAgo <= 14; daysAgo++) {
      final day = now.dateOnly.subtract(Duration(days: daysAgo));
      final doses = _dosesOn(day).where(
        (d) => d.scheduledAt.isBefore(now.subtract(const Duration(hours: 2))),
      );
      var i = 0;
      for (final dose in doses) {
        i++;
        if (daysAgo > 0 && (daysAgo + i) % 11 == 0) {
          _responses[dose.id] = (
            result: DoseStatus.skipped,
            at: dose.scheduledAt,
            snoozedUntil: null,
          );
        } else if (daysAgo > 0 && (daysAgo * 3 + i) % 13 == 0) {
          continue; // Left without a response: shows as missed.
        } else {
          final at = dose.scheduledAt.add(const Duration(minutes: 6));
          _responses[dose.id] = (
            result: DoseStatus.taken,
            at: at,
            snoozedUntil: null,
          );
        }
      }
    }
  }
}

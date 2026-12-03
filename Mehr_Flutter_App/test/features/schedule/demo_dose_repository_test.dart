import 'package:flutter_test/flutter_test.dart';
import 'package:intelligent_medication_assistant/features/schedule/data/demo_dose_repository.dart';
import 'package:intelligent_medication_assistant/features/schedule/data/dose.dart';

import '../../helpers/pump_app.dart';

void main() {
  late DateTime now;
  late DemoDoseRepository repo;

  setUp(() {
    now = testNow; // 1:10 PM
    repo = DemoDoseRepository(clock: () => now);
  });

  String id(String key, int hour) =>
      DemoDoseRepository.idFor(testNow, key, (hour, 0));

  test(
    "today's doses are in time order with statuses relative to now",
    () async {
      final doses = await repo.dosesOn(testNow);

      expect(doses.map((d) => d.scheduledAt.hour), [8, 9, 14, 20, 22]);
      expect(doses.map((d) => d.status), [
        DoseStatus.taken, // 8:00, seeded as taken (> 2 h ago)
        DoseStatus.taken, // 9:00
        DoseStatus.upcoming, // 2:00 PM, due window opens at 1:30 PM
        DoseStatus.upcoming,
        DoseStatus.upcoming,
      ]);
    },
  );

  test(
    'a dose is due from 30 min before to 60 min after, then missed',
    () async {
      now = DateTime(2026, 12, 3, 13, 30);
      expect((await repo.dose(id('norvasc', 14))).status, DoseStatus.due);
      now = DateTime(2026, 12, 3, 15, 0);
      expect((await repo.dose(id('norvasc', 14))).status, DoseStatus.due);
      now = DateTime(2026, 12, 3, 15, 1);
      expect((await repo.dose(id('norvasc', 14))).status, DoseStatus.missed);
    },
  );

  test('responses are recorded and can be undone', () async {
    final norvasc = id('norvasc', 14);
    await repo.markTaken(norvasc);
    final taken = await repo.dose(norvasc);
    expect(taken.status, DoseStatus.taken);
    expect(taken.respondedAt, now);

    await repo.skip(norvasc);
    expect((await repo.dose(norvasc)).status, DoseStatus.skipped);

    await repo.clearResponse(norvasc);
    expect((await repo.dose(norvasc)).status, DoseStatus.upcoming);
  });

  test('snoozing moves the due window', () async {
    final norvasc = id('norvasc', 14);
    now = DateTime(2026, 12, 3, 14, 0);
    await repo.snooze(norvasc, const Duration(hours: 1));
    final dose = await repo.dose(norvasc);
    expect(dose.snoozedUntil, DateTime(2026, 12, 3, 15, 0));
    expect(dose.status, DoseStatus.upcoming);
  });

  test('adherence counts only doses whose time has passed', () async {
    final today = await repo.adherence(from: testNow, to: testNow);
    expect(today, (taken: 2, total: 2));

    final week = await repo.adherence(
      from: testNow.subtract(const Duration(days: 6)),
      to: testNow,
    );
    expect(week.total, greaterThan(20));
    expect(
      week.taken,
      lessThan(week.total),
    ); // History includes skipped and missed doses.
  });

  test('medicines outside their course are not scheduled', () async {
    final longAgo = await repo.dosesOn(
      testNow.subtract(const Duration(days: 60)),
    );
    expect(longAgo, isEmpty);
  });
}

import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../../core/utils/clock.dart';
import '../../data/demo_dose_repository.dart';
import '../../data/dose.dart';
import '../../data/dose_repository.dart';

/// Always demo for now: see [DoseRepository] for the backend gaps.
final doseRepositoryProvider = Provider<DoseRepository>(
  (ref) => DemoDoseRepository(clock: ref.watch(clockProvider)),
);

/// Doses on one calendar day, in time order. Pass a date-only value.
final dosesOnProvider = FutureProvider.autoDispose.family<List<Dose>, DateTime>(
  (ref, day) => ref.watch(doseRepositoryProvider).dosesOn(day),
);

final doseProvider = FutureProvider.autoDispose.family<Dose, String>(
  (ref, id) => ref.watch(doseRepositoryProvider).dose(id),
);

/// Responds to a dose and refreshes every view that shows doses.
final doseActionsProvider = Provider<DoseActions>(DoseActions.new);

class DoseActions {
  DoseActions(this._ref);

  final Ref _ref;

  DoseRepository get _repo => _ref.read(doseRepositoryProvider);

  Future<void> markTaken(String id) => _run(() => _repo.markTaken(id));

  Future<void> skip(String id) => _run(() => _repo.skip(id));

  Future<void> snooze(String id, Duration delay) =>
      _run(() => _repo.snooze(id, delay));

  Future<void> undo(String id) => _run(() => _repo.clearResponse(id));

  Future<void> _run(Future<void> Function() action) async {
    await action();
    _ref
      ..invalidate(dosesOnProvider)
      ..invalidate(doseProvider);
  }
}

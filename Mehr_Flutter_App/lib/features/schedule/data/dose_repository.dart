import 'dose.dart';

typedef Adherence = ({int taken, int total});

/// Scheduled doses and the patient's responses to them.
///
/// Only a demo implementation exists: the backend has no endpoint that maps
/// the user to their patient record (G-01) or that records taken/skipped
/// responses (G-02).
abstract interface class DoseRepository {
  Future<List<Dose>> dosesOn(DateTime day);

  Future<Dose> dose(String id);

  /// Doses taken out of doses scheduled in [from]..[to] (inclusive days),
  /// counting only doses whose time has passed.
  Future<Adherence> adherence({required DateTime from, required DateTime to});

  Future<void> markTaken(String id);

  Future<void> skip(String id);

  Future<void> snooze(String id, Duration delay);

  /// Undoes the last response.
  Future<void> clearResponse(String id);
}

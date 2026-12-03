/// What the patient did with a dose; carried to the confirmation screen.
enum DoseResult {
  taken,
  skipped,
  snoozed;

  static DoseResult? parse(String value) =>
      values.where((r) => r.name == value).firstOrNull;
}

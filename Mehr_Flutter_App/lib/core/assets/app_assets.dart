/// An image asset paired with its alt text (D-025). Alt text is required:
/// there is no way to reference an image without describing it.
class AssetRef {
  const AssetRef(this.path, this.alt);

  final String path;
  final String alt;
}

/// Registry of every image the app ships (ui_plan.md §7).
abstract final class AppAssets {
  static const logoMark = AssetRef(
    'assets/images/brand/logo_mark.png',
    'MediGuard AI logo',
  );
  static const onboardingScan = AssetRef(
    'assets/images/onboarding/scan_prescription.png',
    'A phone scanning a paper prescription',
  );
  static const onboardingReminders = AssetRef(
    'assets/images/onboarding/dose_reminders.png',
    'A phone showing a medicine reminder beside a pill pack',
  );
  static const onboardingCaregiver = AssetRef(
    'assets/images/onboarding/caregiver.png',
    'An older patient and a family caregiver looking at a phone together',
  );
  static const samplePrescription = AssetRef(
    'assets/images/demo/sample_prescription.jpg',
    'Sample prescription image used for demonstration',
  );
}

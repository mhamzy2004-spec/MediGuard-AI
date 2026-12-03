import 'dart:typed_data';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:image_picker/image_picker.dart';

import '../../data/demo_prescription_repository.dart';
import '../../data/extracted_prescription.dart';
import '../../data/prescription_repository.dart';

final imagePickerProvider = Provider<ImagePicker>((ref) => ImagePicker());

/// Always demo for now: see [PrescriptionRepository] for the gaps.
final prescriptionRepositoryProvider = Provider<PrescriptionRepository>(
  (ref) => DemoPrescriptionRepository(),
);

/// The prescription photo carried from Scan to Review. Kept until the
/// review is confirmed or discarded, so the patient can always see it.
class ScanPhotoNotifier extends Notifier<Uint8List?> {
  @override
  Uint8List? build() => null;

  void set(Uint8List photo) => state = photo;

  void clear() => state = null;
}

final scanPhotoProvider = NotifierProvider<ScanPhotoNotifier, Uint8List?>(
  ScanPhotoNotifier.new,
);

/// What was read from the current photo.
final extractionProvider = FutureProvider.autoDispose<List<ExtractedMedicine>>((
  ref,
) {
  final photo = ref.watch(scanPhotoProvider);
  if (photo == null) return const [];
  return ref.watch(prescriptionRepositoryProvider).extract(photo);
});

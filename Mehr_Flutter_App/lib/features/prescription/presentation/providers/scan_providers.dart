import 'dart:typed_data';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:image_picker/image_picker.dart';

import '../../../../core/config/demo_mode.dart';
import '../../../../core/network/api_client.dart';
import '../../../auth/presentation/providers/session_provider.dart';

import '../../data/api_prescription_repository.dart';
import '../../data/demo_prescription_repository.dart';
import '../../data/extracted_prescription.dart';
import '../../data/prescription_repository.dart';

final imagePickerProvider = Provider<ImagePicker>((ref) => ImagePicker());

final prescriptionRepositoryProvider = Provider<PrescriptionRepository>((ref) {
  final demo = ref.watch(demoModeProvider);
  final userId = ref.watch(
    sessionProvider.select((session) => session.value?.id),
  );

  if (demo) {
    return DemoPrescriptionRepository();
  }

  var active = true;
  ref.onDispose(() => active = false);

  return ApiPrescriptionRepository(
    ref.watch(apiClientProvider),
    () =>
        active &&
        userId != null &&
        ref.read(sessionProvider).value?.id == userId,
  );
});

class ScanPhotoNotifier extends Notifier<Uint8List?> {
  @override
  Uint8List? build() {
    ref.watch(sessionProvider.select((session) => session.value?.id));

    return null;
  }

  void set(Uint8List photo) => state = photo;

  void clear() => state = null;
}

final scanPhotoProvider = NotifierProvider<ScanPhotoNotifier, Uint8List?>(
  ScanPhotoNotifier.new,
);

final extractionProvider = FutureProvider.autoDispose<List<ExtractedMedicine>>((
  ref,
) {
  final photo = ref.watch(scanPhotoProvider);

  if (photo == null) {
    return const [];
  }

  return ref.watch(prescriptionRepositoryProvider).extract(photo);
});

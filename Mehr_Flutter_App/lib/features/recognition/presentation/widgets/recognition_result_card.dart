import 'package:material_ui/material_ui.dart';

import '../../../../app/theme/app_spacing.dart';
import '../../data/recognition_result.dart';

class RecognitionResultCard extends StatelessWidget {
  const RecognitionResultCard({
    super.key,
    required this.result,
    required this.confirmed,
    required this.onConfirmationChanged,
  });

  final RecognitionResult result;
  final bool confirmed;
  final ValueChanged<bool> onConfirmationChanged;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final text = Theme.of(context).textTheme;
    final medicine = result.medicine;

    if (!result.hasCandidate || medicine == null) {
      return Card(
        child: Padding(
          padding: const EdgeInsets.all(AppSpacing.md),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Icon(Icons.info_outline, color: scheme.primary, size: 32),
              const SizedBox(height: AppSpacing.sm),
              Text(
                result.isUncertain
                    ? 'Recognition uncertain'
                    : 'Medicine not recognized',
                style: text.titleLarge,
              ),
              const SizedBox(height: AppSpacing.xs),
              Text(result.message),
              const SizedBox(height: AppSpacing.sm),
              const Text(
                'Try another clear image of the original medicine box. Do not use this result to make medication decisions.',
              ),
            ],
          ),
        ),
      );
    }

    final rxnormDetails = result.rxnorm?['details'];
    final rxnormName = rxnormDetails is Map
        ? rxnormDetails['medicine_name']?.toString()
        : null;

    final rxnormCode = rxnormDetails is Map
        ? rxnormDetails['rxcui']?.toString()
        : null;

    return Card(
      child: Padding(
        padding: const EdgeInsets.all(AppSpacing.md),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Icon(Icons.medication_outlined, color: scheme.primary),
                const SizedBox(width: AppSpacing.xs),
                Expanded(
                  child: Text(
                    'Possible medicine identified',
                    style: text.titleMedium,
                  ),
                ),
              ],
            ),
            const SizedBox(height: AppSpacing.sm),
            Text(medicine.medicineName, style: text.headlineSmall),
            const Divider(),
            _detail('Medicine ID', medicine.drugId),
            _detail('Brand', medicine.brandName),
            _detail('Generic name', medicine.genericName),
            _detail('Active ingredient', medicine.activeIngredient),
            _detail('Strength', medicine.strength),
            _detail('Dosage form', medicine.dosageForm),
            _detail('Manufacturer', medicine.manufacturer),
            _detail('AI model', result.modelVersion),
            const Divider(),
            Text('RxNorm reference', style: text.titleMedium),
            const SizedBox(height: AppSpacing.xs),
            if (result.rxnorm?['status'] == 'PRELIMINARY_MATCH') ...[
              _detail('RxCUI', rxnormCode),
              _detail('RxNorm name', rxnormName),
              const Text('Preliminary reference — not a verified match.'),
            ] else
              const Text('No confirmed RxNorm reference available.'),
            const SizedBox(height: AppSpacing.md),
            Container(
              padding: const EdgeInsets.all(AppSpacing.sm),
              decoration: BoxDecoration(
                color: scheme.errorContainer,
                borderRadius: BorderRadius.circular(12),
              ),
              child: Text(
                result.message,
                style: TextStyle(color: scheme.onErrorContainer),
              ),
            ),
            const SizedBox(height: AppSpacing.sm),
            CheckboxListTile(
              contentPadding: EdgeInsets.zero,
              value: confirmed,
              controlAffinity: ListTileControlAffinity.leading,
              title: const Text(
                'I have compared the name, strength and dosage form with the original packaging.',
              ),
              onChanged: (value) => onConfirmationChanged(value ?? false),
            ),
            if (confirmed)
              const Text(
                'Packaging comparison acknowledged. Clinical verification is still pending.',
              ),
          ],
        ),
      ),
    );
  }

  Widget _detail(String label, String? value) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 5),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Expanded(child: Text(label)),
          Expanded(
            child: Text(
              value == null || value.isEmpty ? 'Not available' : value,
              textAlign: TextAlign.end,
              style: const TextStyle(fontWeight: FontWeight.w600),
            ),
          ),
        ],
      ),
    );
  }
}

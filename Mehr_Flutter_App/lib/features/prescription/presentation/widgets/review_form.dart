import 'dart:typed_data';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../../../app/routing/routes.dart';
import '../../../../app/theme/app_icons.dart';
import '../../../../app/theme/app_spacing.dart';

import '../../../../core/config/demo_mode.dart';
import '../../../../core/widgets/buttons/app_button.dart';
import '../../../../core/widgets/feedback/confirm_sheet.dart';
import '../../../../core/widgets/feedback/notice_banner.dart';
import '../../../../core/widgets/layout/app_scaffold.dart';

import '../../data/extracted_prescription.dart';
import '../providers/scan_providers.dart';

import 'medicine_draft.dart';
import 'medicine_review_card.dart';
import 'prescription_photo_tile.dart';

class ReviewForm extends ConsumerStatefulWidget {
  const ReviewForm({super.key, required this.photo, required this.extracted});

  final Uint8List photo;
  final List<ExtractedMedicine> extracted;

  @override
  ConsumerState<ReviewForm> createState() => _ReviewFormState();
}

class _ReviewFormState extends ConsumerState<ReviewForm> {
  final _form = GlobalKey<FormState>();

  late final _drafts = [
    for (final m in widget.extracted) MedicineDraft.fromExtracted(m),
  ];

  bool _checked = false;
  bool _saving = false;

  @override
  void dispose() {
    for (final d in _drafts) {
      d.dispose();
    }

    super.dispose();
  }

  void _remove(MedicineDraft draft) {
    if (_saving) return;

    setState(() {
      _drafts.remove(draft);
      _checked = false;
    });

    WidgetsBinding.instance.addPostFrameCallback((_) {
      draft.dispose();
    });
  }

  void _addMedicine() {
    if (_saving || _drafts.length >= 50) return;

    setState(() {
      _drafts.add(MedicineDraft.empty());
      _checked = false;
    });
  }

  Future<void> _cancel() async {
    if (_saving) return;

    final discard = await showConfirmSheet(
      context,
      title: 'Discard this prescription?',
      message: 'The photo and any changes you made will be lost.',
      confirmLabel: 'Discard',
      cancelLabel: 'Keep reviewing',
    );

    if (!discard || !mounted) return;

    ref.read(scanPhotoProvider.notifier).clear();

    context.go(Routes.scan);
  }

  Future<void> _confirm() async {
    if (_saving || !_checked || _drafts.isEmpty) return;

    final messenger = ScaffoldMessenger.of(context);

    if (_form.currentState?.validate() != true) {
      messenger.showSnackBar(
        const SnackBar(
          content: Text(
            'Enter the missing details from your original prescription.',
          ),
        ),
      );

      return;
    }

    FocusScope.of(context).unfocus();

    final reviewedMedicines = [for (final draft in _drafts) draft.toReviewed()];

    setState(() => _saving = true);

    try {
      await ref.read(prescriptionRepositoryProvider).submit(reviewedMedicines);

      if (!mounted) return;

      final isDemo = ref.read(demoModeProvider);

      ref.read(scanPhotoProvider.notifier).clear();

      messenger.showSnackBar(
        SnackBar(
          content: Text(
            isDemo
                ? 'Demo prescription saved.'
                : 'Prescription saved. Clinical verification is pending.',
          ),
        ),
      );

      context.go(Routes.home);
    } catch (_) {
      if (!mounted) return;

      messenger.showSnackBar(
        const SnackBar(
          content: Text(
            'Prescription could not be confirmed as saved. '
            'Check your connection and saved records before retrying.',
          ),
        ),
      );
    } finally {
      if (mounted) {
        setState(() => _saving = false);
      }
    }
  }

  String _rxnormLabel(String? status) {
    switch (status) {
      case 'REFERENCE_FOUND':
        return 'Reference found';

      case 'MULTIPLE_REFERENCES':
        return 'Multiple possible references';

      case 'NO_MATCH':
        return 'No reference found';

      case 'UNAVAILABLE':
        return 'Service unavailable';

      default:
        return 'Not checked';
    }
  }

  Widget _buildReferenceCard(BuildContext context, ExtractedMedicine medicine) {
    final theme = Theme.of(context);

    final name =
        medicine.fields[MedicineField.name]?.value ?? 'Extracted medicine';

    final dictionaryMatch = medicine.matchStatus == 'LOCAL_DICTIONARY_MATCH';

    final confidence = medicine.lineConfidence == null
        ? 'Unavailable'
        : '${(medicine.lineConfidence! * 100).toStringAsFixed(2)}%';

    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Icon(
                  dictionaryMatch
                      ? Icons.info_outline
                      : Icons.warning_amber_rounded,
                  color: dictionaryMatch
                      ? theme.colorScheme.primary
                      : theme.colorScheme.error,
                ),
                const SizedBox(width: 10),
                Expanded(child: Text(name, style: theme.textTheme.titleMedium)),
              ],
            ),

            const SizedBox(height: 12),

            Text(
              dictionaryMatch
                  ? 'Dictionary match: Found'
                  : 'Dictionary match: Unmatched candidate',
            ),

            const SizedBox(height: 6),

            Text('OCR line confidence: $confidence'),

            const SizedBox(height: 6),

            Text('RxNorm: ${_rxnormLabel(medicine.rxnormStatus)}'),

            if (medicine.rxcuis.isNotEmpty) ...[
              const SizedBox(height: 6),
              Text('RxCUI: ${medicine.rxcuis.join(", ")}'),
            ],

            const SizedBox(height: 12),

            Text(
              'Original AI extraction — not clinically verified.',
              style: theme.textTheme.bodySmall?.copyWith(
                color: theme.colorScheme.error,
              ),
            ),
          ],
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    const gap = SizedBox(height: AppSpacing.md);

    final isDemo = ref.watch(demoModeProvider);

    return AppScaffold(
      title: 'Review prescription',

      demoReason: isDemo ? 'Demo mode: sample prescription values.' : null,

      maxWidth: 880,

      body: Form(
        key: _form,

        onChanged: () {
          if (_checked && !_saving) {
            setState(() => _checked = false);
          }
        },

        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            PrescriptionPhotoTile(photo: widget.photo),

            gap,

            const NoticeBanner(
              tone: NoticeTone.warning,
              title: 'Review required',
              message:
                  'Compare every extracted field with your original '
                  'prescription. AI results and RxNorm references do '
                  'not establish clinical verification.',
            ),

            gap,

            if (widget.extracted.isEmpty) ...[
              const NoticeBanner(
                tone: NoticeTone.warning,
                title: 'No medicines extracted',
                message:
                    'Retake the prescription photo or manually enter '
                    'the details from your original prescription. '
                    'Do not guess missing information.',
              ),

              gap,
            ],

            if (!isDemo &&
                widget.extracted.any(
                  (medicine) => medicine.matchStatus != null,
                )) ...[
              Text(
                'AI extraction references',
                style: Theme.of(context).textTheme.titleLarge,
              ),

              gap,

              for (final medicine in widget.extracted)
                if (medicine.matchStatus != null) ...[
                  _buildReferenceCard(context, medicine),
                  gap,
                ],

              const NoticeBanner(
                tone: NoticeTone.warning,
                title: 'Reference information only',
                message:
                    'These references describe the original OCR '
                    'results, not any medicine details you edit below.',
              ),

              gap,
            ],

            Text(
              'Medicine details',
              style: Theme.of(context).textTheme.titleLarge,
            ),

            gap,

            AbsorbPointer(
              absorbing: _saving,

              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  for (final (i, draft) in _drafts.indexed) ...[
                    MedicineReviewCard(
                      key: ObjectKey(draft),
                      index: i,
                      draft: draft,
                      onRemove: _saving ? null : () => _remove(draft),
                    ),

                    gap,
                  ],
                ],
              ),
            ),

            Align(
              alignment: AlignmentDirectional.centerStart,

              child: AppButton(
                label: 'Add another medicine',
                icon: AppIcons.add,
                variant: AppButtonVariant.secondary,
                expand: false,
                onPressed: _saving || _drafts.length >= 50
                    ? null
                    : _addMedicine,
              ),
            ),

            const SizedBox(height: AppSpacing.lg),

            CheckboxListTile(
              value: _checked,

              onChanged: _saving || _drafts.isEmpty
                  ? null
                  : (v) => setState(() => _checked = v ?? false),

              controlAffinity: ListTileControlAffinity.leading,

              contentPadding: EdgeInsets.zero,

              title: const Text(
                "I've checked every detail against my original prescription.",
              ),
            ),

            const SizedBox(height: AppSpacing.md),

            AppButton(
              label: 'Save reviewed prescription',

              isLoading: _saving,

              onPressed: !_saving && _checked && _drafts.isNotEmpty
                  ? _confirm
                  : null,
            ),

            const SizedBox(height: AppSpacing.xs),

            AppButton(
              label: 'Cancel',
              variant: AppButtonVariant.tertiary,
              onPressed: _saving ? null : _cancel,
            ),
          ],
        ),
      ),
    );
  }
}

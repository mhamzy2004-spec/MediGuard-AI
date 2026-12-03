import 'dart:typed_data';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../../../app/routing/routes.dart';
import '../../../../app/theme/app_icons.dart';
import '../../../../app/theme/app_spacing.dart';
import '../../../../core/widgets/buttons/app_button.dart';
import '../../../../core/widgets/feedback/confirm_sheet.dart';
import '../../../../core/widgets/feedback/notice_banner.dart';
import '../../../../core/widgets/layout/app_scaffold.dart';
import '../../data/extracted_prescription.dart';
import '../providers/scan_providers.dart';
import 'medicine_draft.dart';
import 'medicine_review_card.dart';
import 'prescription_photo_tile.dart';

/// The review step itself: every medicine editable, uncertain values
/// flagged, and an explicit "I've checked" before saving. Nothing is
/// scheduled from unreviewed values (doc/AGENT_PROJECT_CONTEXT.md §2).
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

  void _remove(MedicineDraft draft) => setState(() {
    _drafts.remove(draft);
    draft.dispose();
  });

  Future<void> _cancel() async {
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
    final messenger = ScaffoldMessenger.of(context);
    if (!_form.currentState!.validate()) {
      messenger.showSnackBar(
        const SnackBar(
          content: Text(
            'Some details are missing. Fill in the highlighted fields.',
          ),
        ),
      );
      return;
    }
    setState(() => _saving = true);
    try {
      await ref.read(prescriptionRepositoryProvider).submit([
        for (final d in _drafts) d.toReviewed(),
      ]);
      if (!mounted) return;
      ref.read(scanPhotoProvider.notifier).clear();
      messenger.showSnackBar(
        const SnackBar(
          content: Text(
            'Prescription saved. Reminders start after it has been verified.',
          ),
        ),
      );
      context.go(Routes.schedule);
    } finally {
      if (mounted) setState(() => _saving = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    const gap = SizedBox(height: AppSpacing.md);
    return AppScaffold(
      title: 'Review prescription',
      demoReason:
          "Prescription reading isn't connected yet, so these are sample "
          'values.',
      maxWidth: 880,
      body: Form(
        key: _form,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            PrescriptionPhotoTile(photo: widget.photo),
            gap,
            const NoticeBanner(
              tone: NoticeTone.warning,
              title: 'Please check the extracted details',
              message:
                  'Compare every field with your prescription. Fields marked '
                  '"Check this value" were hard to read or missing.',
            ),
            gap,
            for (final (i, draft) in _drafts.indexed) ...[
              MedicineReviewCard(
                key: ObjectKey(draft),
                index: i,
                draft: draft,
                onRemove: _drafts.length > 1 ? () => _remove(draft) : null,
              ),
              gap,
            ],
            Align(
              alignment: AlignmentDirectional.centerStart,
              child: AppButton(
                label: 'Add another medicine',
                icon: AppIcons.add,
                variant: AppButtonVariant.secondary,
                expand: false,
                onPressed: () =>
                    setState(() => _drafts.add(MedicineDraft.empty())),
              ),
            ),
            const SizedBox(height: AppSpacing.lg),
            CheckboxListTile(
              value: _checked,
              onChanged: (v) => setState(() => _checked = v ?? false),
              controlAffinity: ListTileControlAffinity.leading,
              contentPadding: EdgeInsets.zero,
              title: const Text(
                "I've checked every detail against my paper prescription",
              ),
            ),
            const SizedBox(height: AppSpacing.md),
            // Actions follow the check they depend on, rather than being
            // pinned: on phones a pinned bar would hide half the form.
            AppButton(
              label: 'Confirm prescription',
              isLoading: _saving,
              onPressed: _checked && _drafts.isNotEmpty ? _confirm : null,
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

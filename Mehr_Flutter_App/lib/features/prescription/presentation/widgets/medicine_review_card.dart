import 'package:material_ui/material_ui.dart';

import '../../../../app/theme/app_icons.dart';
import '../../../../app/theme/app_spacing.dart';
import '../../../../core/widgets/fields/app_text_field.dart';
import '../../../../core/widgets/layout/app_card.dart';
import '../../../schedule/data/dose.dart';
import '../../data/extracted_prescription.dart';
import 'medicine_draft.dart';

/// Every field of one medicine, all editable (doc/UI_DESIGN_SPEC.md §8).
/// Uncertain or missing values are flagged until the patient changes them.
/// Two columns when there is room.
class MedicineReviewCard extends StatelessWidget {
  const MedicineReviewCard({
    super.key,
    required this.index,
    required this.draft,
    this.onRemove,
  });

  final int index;
  final MedicineDraft draft;
  final VoidCallback? onRemove;

  /// Long values get the full width; short ones (strength, dose, how
  /// often, how long) pair up to cut scrolling.
  static const _fullWidth = {
    MedicineField.name,
    MedicineField.timing,
    MedicineField.instructions,
  };

  @override
  Widget build(BuildContext context) {
    return AppCard(
      child: LayoutBuilder(
        builder: (context, constraints) {
          final twoColumns = constraints.maxWidth >= 300;
          final half = twoColumns
              ? (constraints.maxWidth - AppSpacing.md) / 2
              : constraints.maxWidth;
          double widthOf(MedicineField f) =>
              _fullWidth.contains(f) ? constraints.maxWidth : half;

          return Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Row(
                children: [
                  Expanded(
                    child: Semantics(
                      header: true,
                      child: Text(
                        'Medicine ${index + 1}',
                        style: Theme.of(context).textTheme.titleMedium,
                      ),
                    ),
                  ),
                  if (onRemove != null)
                    IconButton(
                      tooltip: 'Remove medicine ${index + 1}',
                      icon: const Icon(AppIcons.remove),
                      onPressed: onRemove,
                    ),
                ],
              ),
              const SizedBox(height: AppSpacing.sm),
              Wrap(
                spacing: AppSpacing.md,
                runSpacing: AppSpacing.md,
                children: [
                  for (final field in MedicineField.values)
                    SizedBox(
                      width: widthOf(field),
                      child: _ReviewField(draft: draft, field: field),
                    ),
                  SizedBox(
                    width: constraints.maxWidth >= 520
                        ? half
                        : constraints.maxWidth,
                    child: _MealField(draft: draft),
                  ),
                ],
              ),
            ],
          );
        },
      ),
    );
  }
}

class _ReviewField extends StatelessWidget {
  const _ReviewField({required this.draft, required this.field});

  final MedicineDraft draft;
  final MedicineField field;

  @override
  Widget build(BuildContext context) {
    final controller = draft.controllers[field]!;
    return ValueListenableBuilder(
      valueListenable: controller,
      builder: (context, _, _) => AppTextField(
        label: field.required ? field.label : '${field.label} (optional)',
        hint: field.hint,
        controller: controller,
        needsReview: draft.needsReview(field),
        maxLines: field == MedicineField.instructions ? 3 : 1,
        textInputAction: TextInputAction.next,
        validator: field.required
            ? (v) => (v ?? '').trim().isEmpty ? field.missing : null
            : null,
      ),
    );
  }
}

class _MealField extends StatefulWidget {
  const _MealField({required this.draft});

  final MedicineDraft draft;

  @override
  State<_MealField> createState() => _MealFieldState();
}

class _MealFieldState extends State<_MealField> {
  @override
  Widget build(BuildContext context) {
    return DropdownButtonFormField<MealTiming?>(
      initialValue: widget.draft.meal,
      decoration: const InputDecoration(labelText: 'Meal instruction'),
      items: [
        const DropdownMenuItem(value: null, child: Text('Not specified')),
        for (final meal in MealTiming.values)
          DropdownMenuItem(value: meal, child: Text(meal.label)),
      ],
      onChanged: (meal) => setState(() => widget.draft.meal = meal),
    );
  }
}

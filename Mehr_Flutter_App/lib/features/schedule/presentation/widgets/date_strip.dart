import 'package:material_ui/material_ui.dart';

import '../../../../app/theme/app_spacing.dart';
import '../../../../core/utils/clock.dart';
import '../../../../core/utils/formatters.dart';

/// A week of selectable days centred on today. Today is labelled, the
/// selection is filled, and both are announced to screen readers.
class DateStrip extends StatelessWidget {
  const DateStrip({
    super.key,
    required this.today,
    required this.selected,
    required this.onSelected,
  });

  final DateTime today;
  final DateTime selected;
  final ValueChanged<DateTime> onSelected;

  @override
  Widget build(BuildContext context) {
    final days = [for (var i = -3; i <= 3; i++) today.add(Duration(days: i))];
    return SingleChildScrollView(
      scrollDirection: Axis.horizontal,
      child: Row(
        children: [
          for (final day in days)
            Padding(
              padding: const EdgeInsets.only(right: AppSpacing.xs),
              child: _DayChip(
                day: day,
                isToday: day.isSameDay(today),
                isSelected: day.isSameDay(selected),
                onTap: () => onSelected(day),
              ),
            ),
        ],
      ),
    );
  }
}

class _DayChip extends StatelessWidget {
  const _DayChip({
    required this.day,
    required this.isToday,
    required this.isSelected,
    required this.onTap,
  });

  final DateTime day;
  final bool isToday;
  final bool isSelected;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final text = Theme.of(context).textTheme;
    final fg = isSelected ? scheme.onPrimary : scheme.onSurface;

    return Semantics(
      button: true,
      onTap: onTap,
      selected: isSelected,
      label: '${isToday ? 'Today, ' : ''}${Formatters.longDay(day)}',
      excludeSemantics: true,
      child: Material(
        color: isSelected ? scheme.primary : scheme.surface,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(AppRadius.control),
          side: BorderSide(
            color: isSelected ? scheme.primary : scheme.outlineVariant,
          ),
        ),
        child: InkWell(
          onTap: onTap,
          customBorder: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(AppRadius.control),
          ),
          child: SizedBox(
            width: 52,
            child: Padding(
              padding: const EdgeInsets.symmetric(vertical: AppSpacing.xs),
              child: Column(
                children: [
                  Text(
                    isToday ? 'Today' : Formatters.weekday(day),
                    style: text.labelSmall?.copyWith(color: fg),
                  ),
                  const SizedBox(height: 2),
                  Text(
                    '${day.day}',
                    style: text.titleMedium?.copyWith(color: fg),
                  ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}

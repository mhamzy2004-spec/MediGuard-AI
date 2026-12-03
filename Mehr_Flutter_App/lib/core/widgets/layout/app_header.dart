import 'package:material_ui/material_ui.dart';

import '../../../app/theme/app_spacing.dart';
import '../feedback/sample_data_label.dart';

/// The same header on every screen (D-036, D-041): optional back or close
/// button, a 24 px title that wraps instead of truncating, a quiet subtitle
/// line with the sample-data label, and trailing actions such as the bell.
class AppHeader extends StatelessWidget {
  const AppHeader({
    super.key,
    this.title,
    this.subtitle,
    this.demoReason,
    this.leading,
    this.actions = const [],
  });

  final String? title;
  final String? subtitle;

  /// When set, a "Sample data" label explains why the data isn't real.
  final String? demoReason;
  final Widget? leading;
  final List<Widget> actions;

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    final hasMeta = subtitle != null || demoReason != null;

    return Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        ?leading,
        Expanded(
          child: Padding(
            // Centres the first title line on the 48 px icon buttons.
            padding: EdgeInsets.only(
              top: AppSpacing.xs,
              left: leading == null ? 0 : AppSpacing.xxs,
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                if (title != null)
                  Semantics(
                    header: true,
                    child: Text(title!, style: text.headlineSmall),
                  ),
                if (hasMeta)
                  Wrap(
                    crossAxisAlignment: WrapCrossAlignment.center,
                    children: [
                      if (subtitle != null)
                        Text(
                          demoReason == null ? subtitle! : '$subtitle  ·  ',
                          style: text.bodyMedium,
                        ),
                      if (demoReason != null)
                        SampleDataLabel(reason: demoReason!),
                    ],
                  ),
              ],
            ),
          ),
        ),
        ...actions,
      ],
    );
  }
}

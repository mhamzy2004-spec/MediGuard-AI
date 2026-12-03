import 'package:material_ui/material_ui.dart';

import '../../../app/theme/app_breakpoints.dart';
import '../../../app/theme/app_icons.dart';
import '../../../app/theme/app_spacing.dart';
import '../../../app/theme/app_tokens.dart';
import 'app_header.dart';

/// Standard screen frame (D-022, D-036, D-041): the [AppHeader] pinned at
/// the top, a safe-area body with responsive padding in a centred
/// max-width column, and an optional pinned action area at the bottom.
///
/// With [scrollable] true (default) the body scrolls as one column. Pass
/// false when the body manages its own scrolling or fills the space.
class AppScaffold extends StatelessWidget {
  const AppScaffold({
    super.key,
    required this.body,
    this.title,
    this.subtitle,
    this.actions = const [],
    this.demoReason,
    this.maxWidth = AppSizes.maxContentWidth,
    this.scrollable = true,
    this.bottomAction,
    this.onClose,
  });

  final Widget body;
  final String? title;
  final String? subtitle;
  final List<Widget> actions;

  /// When set, a "Sample data" label in the header explains the sample data.
  final String? demoReason;
  final double maxWidth;
  final bool scrollable;

  /// Pinned action area above the tab bar (e.g. a dose's responses).
  final Widget? bottomAction;

  /// Way out when the screen was opened directly and there is nothing to go
  /// back to. Shown as a Close button only then.
  final VoidCallback? onClose;

  @override
  Widget build(BuildContext context) {
    final padding = context.windowSize.pagePadding;
    final canPop = ModalRoute.of(context)?.impliesAppBarDismissal ?? false;
    final leading = canPop
        ? const BackButton()
        : onClose == null
        ? null
        : IconButton(
            tooltip: 'Close',
            icon: const Icon(AppIcons.close),
            onPressed: onClose,
          );

    Widget centred(Widget child) => Center(
      heightFactor: 1,
      child: ConstrainedBox(
        constraints: BoxConstraints(maxWidth: maxWidth),
        child: child,
      ),
    );

    // Icon buttons carry 12 px of inner padding: pull them out so their
    // glyphs line up with the page content.
    final header = Padding(
      padding: EdgeInsets.fromLTRB(
        leading == null ? padding : padding - AppSpacing.sm,
        AppSpacing.xs,
        actions.isEmpty ? padding : padding - AppSpacing.sm,
        AppSpacing.xs,
      ),
      child: centred(
        AppHeader(
          title: title,
          subtitle: subtitle,
          demoReason: demoReason,
          leading: leading,
          actions: actions,
        ),
      ),
    );

    final content = scrollable
        ? SingleChildScrollView(
            padding: EdgeInsets.fromLTRB(
              padding,
              AppSpacing.xs,
              padding,
              AppSpacing.xl,
            ),
            child: centred(body),
          )
        : Padding(
            padding: EdgeInsets.fromLTRB(padding, AppSpacing.xs, padding, 0),
            child: Align(
              alignment: Alignment.topCenter,
              child: ConstrainedBox(
                constraints: BoxConstraints(maxWidth: maxWidth),
                child: body,
              ),
            ),
          );

    return Scaffold(
      body: SafeArea(
        bottom: bottomAction == null,
        child: Column(
          children: [
            if (title != null || leading != null) header,
            Expanded(child: content),
          ],
        ),
      ),
      bottomNavigationBar: bottomAction == null
          ? null
          : DecoratedBox(
              decoration: BoxDecoration(
                color: Theme.of(context).scaffoldBackgroundColor,
                border: Border(top: BorderSide(color: context.tokens.hairline)),
              ),
              child: SafeArea(
                top: false,
                child: Padding(
                  padding: EdgeInsets.fromLTRB(
                    padding,
                    AppSpacing.sm,
                    padding,
                    AppSpacing.sm,
                  ),
                  child: centred(bottomAction!),
                ),
              ),
            ),
    );
  }
}

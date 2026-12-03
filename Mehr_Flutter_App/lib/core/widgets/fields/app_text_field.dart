import 'package:material_ui/material_ui.dart';

import '../../../app/theme/app_icons.dart';
import '../../../app/theme/app_tokens.dart';

/// Text input with an always-visible label and inline validation.
///
/// [needsReview] flags values the user must check, e.g. uncertain OCR
/// output (doc/UI_DESIGN_SPEC.md §8): the field gets a "Check this value"
/// helper and an icon, in addition to the amber colour.
class AppTextField extends StatelessWidget {
  const AppTextField({
    super.key,
    required this.label,
    this.controller,
    this.hint,
    this.validator,
    this.keyboardType,
    this.textInputAction,
    this.autofillHints,
    this.obscureText = false,
    this.suffix,
    this.needsReview = false,
    this.enabled = true,
    this.maxLines = 1,
    this.onFieldSubmitted,
  });

  final String label;
  final TextEditingController? controller;
  final String? hint;
  final FormFieldValidator<String>? validator;
  final TextInputType? keyboardType;
  final TextInputAction? textInputAction;
  final Iterable<String>? autofillHints;
  final bool obscureText;
  final Widget? suffix;
  final bool needsReview;
  final bool enabled;
  final int maxLines;
  final ValueChanged<String>? onFieldSubmitted;

  @override
  Widget build(BuildContext context) {
    final review = context.tokens.due;
    OutlineInputBorder? reviewBorder(double width) {
      if (!needsReview) return null;
      final base =
          Theme.of(context).inputDecorationTheme.enabledBorder
              as OutlineInputBorder?;
      return base?.copyWith(
        borderSide: BorderSide(color: review.foreground, width: width),
      );
    }

    return TextFormField(
      controller: controller,
      validator: validator,
      keyboardType: keyboardType,
      textInputAction: textInputAction,
      autofillHints: autofillHints,
      obscureText: obscureText,
      enabled: enabled,
      maxLines: obscureText ? 1 : maxLines,
      onFieldSubmitted: onFieldSubmitted,
      autovalidateMode: AutovalidateMode.onUserInteraction,
      decoration: InputDecoration(
        labelText: label,
        hintText: hint,
        suffixIcon:
            suffix ??
            (needsReview
                ? Icon(AppIcons.needsReview, color: review.foreground)
                : null),
        helperText: needsReview ? 'Check this value' : null,
        helperStyle: needsReview
            ? Theme.of(context).textTheme.bodySmall
                  ?.copyWith(color: review.foreground)
            : null,
        fillColor: needsReview ? review.background : null,
        enabledBorder: reviewBorder(1.5),
        focusedBorder: reviewBorder(2),
      ),
    );
  }
}

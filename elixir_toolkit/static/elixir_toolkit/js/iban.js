/**
 * Contrôle navigateur des champs `[data-iban]` (posé par `IBANField`)
 * - structure (2 lettres pays, 2 chiffres de contrôle, 15 à 34 caractères alphanumériques)
 *   et clé MOD-97, espaces de présentation ignorés
 * - champ invalide via `setCustomValidity` : `checkValidity()` échoue, la soumission
 *   (ou l'ouverture d'une modale de confirmation) est bloquée
 * - message sous le champ, relié par `aria-describedby`, affiché quand le champ est quitté
 *   ou que la validation du formulaire échoue ; masqué dès que la saisie redevient valide
 * - délégation sur `document` : couvre aussi le contenu injecté dynamiquement (HTMX)
 *
 * Confort de saisie uniquement : `IBANValidator` reste appliqué côté serveur.
 */
(function () {
    if (window.ElixirIbanLoaded) return;
    window.ElixirIbanLoaded = true;

    var FIELD = 'input[data-iban]';
    var MESSAGE_FORMAT = 'Veuillez entrer un IBAN valide.';
    var MESSAGE_CHECKSUM = "Les chiffres de contrôle de l'IBAN sont invalides.";

    // Mêmes règles que `validate_iban_structure` / `validate_iban_check_digits` (validators/iban.py)
    function ibanError(value) {
        var iban = value.replace(/[\s-]/g, '').toUpperCase();
        if (!iban) return '';
        if (!/^[A-Z]{2}[0-9]{2}[A-Z0-9]{11,30}$/.test(iban)) return MESSAGE_FORMAT;

        var checkDigits = parseInt(iban.slice(2, 4), 10);
        if (checkDigits < 2 || checkDigits > 98) return MESSAGE_CHECKSUM;

        // MOD-97 calculé par morceaux : le nombre dépasse la précision des entiers JS
        var rearranged = iban.slice(4) + iban.slice(0, 4);
        var remainder = 0;
        for (var i = 0; i < rearranged.length; i++) {
            var digits = parseInt(rearranged[i], 36).toString();
            remainder = parseInt(remainder + digits, 10) % 97;
        }
        return remainder === 1 ? '' : MESSAGE_CHECKSUM;
    }

    // Message d'erreur sous le champ, créé à la première erreur
    function errorElement(field) {
        var id = (field.id || field.name) + '-iban-error';
        var error = document.getElementById(id);
        if (error) return error;

        error = document.createElement('p');
        error.id = id;
        error.className = 'help is-danger is-hidden';
        error.setAttribute('role', 'alert');
        (field.closest('.control') || field).after(error);

        // 1.3.1 / 3.3.1 : erreur reliée au champ
        var describedby = field.getAttribute('aria-describedby');
        field.setAttribute('aria-describedby', describedby ? describedby + ' ' + id : id);
        return error;
    }

    function validate(field) {
        var message = ibanError(field.value);
        field.setCustomValidity(message);
        return message;
    }

    function showError(field, message) {
        if (!message && !document.getElementById((field.id || field.name) + '-iban-error')) return;
        var error = errorElement(field);
        error.textContent = message;
        error.classList.toggle('is-hidden', !message);
        field.classList.toggle('is-danger', !!message);
        field.toggleAttribute('aria-invalid', !!message);
    }

    function isIbanField(target) {
        return target && target.matches && target.matches(FIELD);
    }

    // Saisie : validité mise à jour, erreur masquée dès que la valeur est correcte
    document.addEventListener('input', function (event) {
        if (!isIbanField(event.target)) return;
        if (!validate(event.target)) showError(event.target, '');
    });

    // Champ quitté : erreur affichée
    document.addEventListener('change', function (event) {
        if (!isIbanField(event.target)) return;
        showError(event.target, validate(event.target));
    });

    // `invalid` ne remonte pas : écoute en phase de capture (checkValidity / reportValidity)
    document.addEventListener('invalid', function (event) {
        if (!isIbanField(event.target)) return;
        showError(event.target, validate(event.target));
    }, true);

    // Valeur déjà présente au chargement (ou injectée par HTMX) : validité posée sans erreur affichée
    function initFields(root) {
        (root.querySelectorAll ? root : document).querySelectorAll(FIELD).forEach(validate);
    }

    document.addEventListener('DOMContentLoaded', function () { initFields(document); });
    document.addEventListener('htmx:afterSwap', function (event) { initFields(event.target); });
})();

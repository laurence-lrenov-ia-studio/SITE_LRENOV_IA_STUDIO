<?php
/* =====================================================================
   contact.php — Réception du formulaire de contact L'Rénov IA Studio
   ---------------------------------------------------------------------
   Reçoit les données du formulaire (contact.html) et envoie un email
   récapitulatif à contact@lrenov-ia.studio, puis renvoie le visiteur
   vers contact.html avec un message de succès ou d'erreur.
   Hébergé sur le même domaine → autorisé par le CSP (form-action 'self').
   ===================================================================== */

// Destinataire (ta boîte)
$destinataire = "contact@lrenov-ia.studio";

// On n'accepte que les envois POST
if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    header("Location: contact.html");
    exit;
}

// --- Envoi depuis la page /formations (JavaScript) : réponse JSON au lieu d'une redirection ---
$ajax = !empty($_POST['ajax']);
function termine($ok, $redirection, $ajax) {
    if ($ajax) {
        header('Content-Type: application/json; charset=UTF-8');
        echo json_encode(array('ok' => $ok));
    } else {
        header("Location: " . $redirection);
    }
    exit;
}

// --- Anti-spam : si le champ piège est rempli, c'est un robot → on ignore ---
if (!empty($_POST['_gotcha'])) {
    termine(true, "contact.html?envoye=1", $ajax); // on fait comme si tout allait bien
}

// --- Petite fonction de nettoyage (évite l'injection d'en-têtes) ---
function nettoie($v) {
    $v = trim((string)$v);
    $v = str_replace(array("\r", "\n", "%0a", "%0d"), ' ', $v); // anti header-injection
    return $v;
}

// --- Récupération des champs ---
$nom        = nettoie($_POST['nom']        ?? '');
$email      = nettoie($_POST['email']      ?? '');
$telephone  = nettoie($_POST['telephone']  ?? '');
$entreprise = nettoie($_POST['entreprise'] ?? '');
$secteur    = nettoie($_POST['secteur']    ?? '');
$domaine    = nettoie($_POST['domaine']    ?? '');
$structure  = nettoie($_POST['structure']  ?? '');
$message    = trim((string)($_POST['message'] ?? ''));

// --- Validation minimale ---
if ($nom === '' || !filter_var($email, FILTER_VALIDATE_EMAIL) || $message === '') {
    termine(false, "contact.html?erreur=1#formulaire", $ajax);
}

// --- Construction de l'email ---
$sujet = "Nouvelle demande de contact - " . $nom;

$corps  = "Nouvelle demande depuis le site lrenov-ia.studio\n";
$corps .= "----------------------------------------------\n\n";
$corps .= "Nom        : " . $nom . "\n";
$corps .= "Email      : " . $email . "\n";
$corps .= "Telephone  : " . ($telephone !== '' ? $telephone : '-') . "\n";
$corps .= "Entreprise : " . ($entreprise !== '' ? $entreprise : '-') . "\n";
$corps .= "Secteur    : " . ($secteur !== '' ? $secteur : '-') . "\n";
$corps .= "Domaine    : " . ($domaine !== '' ? $domaine : '-') . "\n";
$corps .= "Equipe     : " . ($structure !== '' ? $structure : '-') . "\n\n";
$corps .= "Message :\n" . $message . "\n\n";
$corps .= "----------------------------------------------\n";
$corps .= "Recu le " . date('d/m/Y a H:i') . "\n";

// --- En-têtes (From sur ton domaine = bonne delivrabilite ; Reply-To = le visiteur) ---
$entetes  = "From: L'Renov IA Studio <" . $destinataire . ">\r\n";
$entetes .= "Reply-To: " . $email . "\r\n";
$entetes .= "Content-Type: text/plain; charset=UTF-8\r\n";

// --- Envoi ---
if (mail($destinataire, $sujet, $corps, $entetes)) {
    termine(true, "contact.html?envoye=1#formulaire", $ajax);
} else {
    termine(false, "contact.html?erreur=1#formulaire", $ajax);
}
?>

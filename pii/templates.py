"""Message fragments with slots, combined into realistic French texts.

PII slots (labelled): {PERSON} {PERSON2} {FIRST} {LAST} {ADDRESS} {PHONE} {EMAIL}
{IBAN} {NIR} {SIREN} {SIRET} {PASSPORT} {ID_CARD} {DOB}
Look-alike slots (NOT labelled): {CITY} {ORDER} {AMOUNT} {DATE} {TIME} {COMPANY}
"""

GREETINGS = [
    "Bonjour,", "Bonjour {PERSON},", "Madame, Monsieur,", "Bonsoir,", "Salut {FIRST} !", "Cher {PERSON},",
    "Chère Madame {LAST},", "Monsieur {LAST},", "Coucou,", "Hello {FIRST},", "Bonjour à tous,", "Bjr,",
    "Bonjour Maître {LAST},", "Docteur,", "Bonjour l'équipe,", "",
]

CLOSINGS = [
    "Cordialement,\n{PERSON}", "Bien à vous,\n{PERSON}", "Merci d'avance,\n{FIRST}", "Bonne journée,\n{PERSON}",
    "Cordialement,\n{PERSON}\n{PHONE}", "Bien cordialement,\n{PERSON}\nTél : {PHONE}\n{EMAIL}",
    "Merci,\n{FIRST}", "A+\n{FIRST}", "Sincères salutations,\n{PERSON}\n{ADDRESS}", "Bisous, {FIRST}",
    "Je vous prie d'agréer, Madame, Monsieur, l'expression de mes salutations distinguées.\n{PERSON}",
    "Cordialement,\n{PERSON} – {COMPANY}\nLigne directe : {PHONE}", "Merci beaucoup !", "Bonne soirée",
    "Cdlt,\n{PERSON}", "",
]

BODIES = [
    # contact details
    "Vous pouvez me joindre au {PHONE} ou par mail à {EMAIL}.",
    "Mon numéro est le {PHONE}, n'hésitez pas à m'appeler après {TIME}.",
    "Pouvez-vous rappeler {PERSON} au {PHONE} ?",
    "Mon adresse mail a changé, c'est désormais {EMAIL}.",
    "Merci d'envoyer la réponse à {EMAIL} et non à mon ancienne adresse.",
    "Pour toute question, contactez {PERSON} ({EMAIL}).",
    "appelle moi au {PHONE} stp",
    "Je suis joignable sur mon portable : {PHONE}.",
    "Le standard est fermé, appelez plutôt {PERSON} sur sa ligne directe au {PHONE}.",
    "Voici le contact de mon collègue : {PERSON}, {PHONE}, {EMAIL}.",
    "tu peux écrire à {EMAIL} c'est son adresse perso",
    "En cas d'urgence, prévenir {PERSON2} au {PHONE}.",
    # addresses
    "J'habite au {ADDRESS}.",
    "Merci de livrer le colis au {ADDRESS}.",
    "Ma nouvelle adresse est : {ADDRESS}.",
    "Le rendez-vous aura lieu au {ADDRESS} le {DATE} à {TIME}.",
    "Adresse de facturation : {ADDRESS}",
    "Je viens de déménager au {ADDRESS}, pouvez-vous mettre à jour mon dossier ?",
    "Le logement est situé {ADDRESS}, au deuxième étage sans ascenseur.",
    "Envoyez le courrier recommandé à {PERSON}, {ADDRESS}.",
    "La livraison prévue à {CITY} n'est jamais arrivée au {ADDRESS}.",
    "je suis au {ADDRESS} tu peux passer me chercher ?",
    # banking
    "Voici mon IBAN pour le remboursement : {IBAN}.",
    "Merci d'effectuer le virement de {AMOUNT} sur le compte {IBAN} au nom de {PERSON}.",
    "Mon RIB a changé, le nouvel IBAN est {IBAN}.",
    "Le prélèvement doit se faire sur l'IBAN {IBAN} (titulaire : {PERSON}).",
    "IBAN : {IBAN}\nBIC : {COMPANY}",
    "Je n'ai pas reçu le virement de {AMOUNT} sur mon compte {IBAN}.",
    "tu peux me rembourser les {AMOUNT} ? mon iban c'est {IBAN}",
    "Le loyer de {AMOUNT} est à verser sur l'IBAN {IBAN} avant le {DATE}.",
    # social security / health
    "Mon numéro de sécurité sociale est le {NIR}.",
    "N° de sécurité sociale : {NIR}",
    "Pour la mutuelle, voici le numéro de sécu de {PERSON} : {NIR}.",
    "Le patient {PERSON}, né le {DOB}, NIR {NIR}, est attendu le {DATE} à {TIME}.",
    "Ma carte vitale porte le numéro {NIR}, la feuille de soins est jointe.",
    "Mme {LAST} (n° sécu {NIR}) n'a pas été remboursée de sa consultation du {DATE}.",
    # companies
    "Notre SIRET est le {SIRET} et notre siège social se trouve au {ADDRESS}.",
    "Entreprise {COMPANY}, SIREN {SIREN}.",
    "Merci d'indiquer le numéro SIRET {SIRET} sur toutes vos factures.",
    "Je suis auto-entrepreneur, mon SIREN est le {SIREN}.",
    "La facture n° {ORDER} a été émise par {COMPANY} (SIRET {SIRET}).",
    "SIREN : {SIREN} – SIRET : {SIRET}",
    # identity documents
    "Mon numéro de passeport est {PASSPORT}, il expire en {DATE}.",
    "Voici la copie de ma carte d'identité n° {ID_CARD}.",
    "Pièce d'identité : CNI n° {ID_CARD}",
    "Le passeport de {PERSON} ({PASSPORT}) doit être renouvelé avant le voyage du {DATE}.",
    "Numéro de la carte nationale d'identité : {ID_CARD}, délivrée à {CITY}.",
    "j'ai perdu mon passeport, le numéro c'était {PASSPORT} je crois",
    # dates of birth
    "Je suis né le {DOB} à {CITY}.",
    "Date de naissance : {DOB}",
    "Ma fille {FIRST} est née le {DOB}.",
    "{PERSON}, né(e) le {DOB}, demeurant {ADDRESS}.",
    "L'assuré, {PERSON}, date de naissance {DOB}, souhaite résilier son contrat.",
    "elle est née le {DOB} mais son dossier indique une autre date",
    # names in context
    "J'ai eu {PERSON} au téléphone ce matin, il m'a dit que le dossier était complet.",
    "{PERSON} et {PERSON2} seront présents à la réunion du {DATE}.",
    "Pouvez-vous transmettre ce message à {PERSON} ?",
    "Je vous écris au sujet de mon fils, {PERSON}, inscrit en classe de CM2.",
    "Le dossier de M. {LAST} est toujours en attente.",
    "C'est {FIRST} qui s'occupe de la commande {ORDER}.",
    "Mme {PERSON} a signalé une fuite d'eau dans son appartement.",
    "{FIRST} m'a dit que tu étais malade, j'espère que ça va mieux !",
    "Le contrat de {PERSON} prend fin le {DATE}.",
    "Votre conseiller, {PERSON}, vous recontactera sous 48 heures.",
    # non-PII content (hard negatives)
    "Ma commande {ORDER} n'est toujours pas arrivée.",
    "Le montant de {AMOUNT} a été débité deux fois.",
    "Je souhaite annuler mon abonnement à compter du {DATE}.",
    "Le magasin de {CITY} est-il ouvert le dimanche ?",
    "La réunion est décalée au {DATE} à {TIME}.",
    "Le colis {ORDER} est bloqué au centre de tri de {CITY}.",
    "Pouvez-vous m'envoyer la facture {ORDER} de {AMOUNT} ?",
    "Le train pour {CITY} part à {TIME}.",
    "La société {COMPANY} a été rachetée l'an dernier.",
    "Je n'arrive pas à me connecter à mon espace client.",
    "Merci pour votre retour rapide.",
    "Le produit est défectueux, je voudrais un échange.",
    "Votre demande a bien été prise en compte.",
]

FORMS = [
    "Nom : {LAST}\nPrénom : {FIRST}\nDate de naissance : {DOB}\nAdresse : {ADDRESS}\nTéléphone : {PHONE}\nEmail : {EMAIL}",
    "NOM : {LAST}\nPRÉNOM : {FIRST}\nN° SS : {NIR}\nIBAN : {IBAN}",
    "Nom et prénom : {PERSON}\nNé(e) le : {DOB}\nCNI : {ID_CARD}\nDomicile : {ADDRESS}",
    "Client : {PERSON} | Tél. {PHONE} | {EMAIL} | Commande {ORDER} | {AMOUNT}",
    "Bénéficiaire : {PERSON}\nIBAN : {IBAN}\nMontant : {AMOUNT}\nMotif : facture {ORDER}",
    "Raison sociale : {COMPANY}\nSIRET : {SIRET}\nSIREN : {SIREN}\nAdresse : {ADDRESS}\nContact : {PERSON} – {PHONE}",
    "Passager : {PERSON}\nPasseport : {PASSPORT}\nDate de naissance : {DOB}\nVol du {DATE} à {TIME}",
    "Locataire : {PERSON}\nAdresse du bien : {ADDRESS}\nLoyer : {AMOUNT}\nDépôt de garantie versé le {DATE}",
    "Patient : {LAST} {FIRST}\nDDN : {DOB}\nNIR : {NIR}\nMédecin traitant : Dr {LAST2}\nTél : {PHONE}",
    "Salarié : {PERSON}\nN° sécurité sociale : {NIR}\nAdresse : {ADDRESS}\nIBAN pour le salaire : {IBAN}",
]

PROMPTS = [
    "Résume ce mail :\n\n{MESSAGE}",
    "Peux-tu répondre poliment à ce message ?\n\n{MESSAGE}",
    "Traduis en anglais : {MESSAGE}",
    "Corrige les fautes : {MESSAGE}",
    "Classe ce ticket client par priorité :\n{MESSAGE}",
    "Extrait les informations importantes de ce texte : {MESSAGE}",
    "Rédige une lettre de résiliation pour {PERSON}, domicilié(e) au {ADDRESS}, contrat n° {ORDER}.",
    "Écris un mail à {PERSON} ({EMAIL}) pour lui proposer un rendez-vous le {DATE}.",
    "Aide-moi à remplir ce formulaire :\n{MESSAGE}",
    "{MESSAGE}",
    "{MESSAGE}",
    "{MESSAGE}",
]

from html import escape
from fastapi import APIRouter
from fastapi.responses import HTMLResponse
from .seo import SITE, social_schema

router = APIRouter()
pages = {
    'about': ('About AdmitAtlas', 'AdmitAtlas helps students in India compare admission routes at home and plan applications abroad.', [
        ('Study in India', 'Explore engineering, medical and MBA programmes. We explain entrance exams, counselling and institution-level seats where available. Only the authorised admissions body can allot a seat.'),
        ('Study abroad', 'Compare courses, eligibility, budgets and application steps for the United States, United Kingdom, Canada, Australia, Ireland, New Zealand, Germany and Dubai.'),
        ('How we help', 'Use the guides and official resources independently or request counselling, document feedback or application preparation. You review your application and make the final decisions.')]),
    'contact': ('Contact us', 'For admissions questions, include the course, campus, intake and deadline. For a service change, use the email from your original request and name the service. We reply by email.', []),
    'faq': ('Frequently asked questions', 'Answers about counselling, applications and payments.', [
        ('Does an enquiry book a session?', 'No. A request gives the team your contact details. Confirm the time, scope and any fees before going ahead.'),
        ('Can you guarantee a management quota seat?', 'No. Eligibility, merit rules, seat availability and official counselling requirements still apply.'),
        ('Can you prepare my application?', 'You can request help preparing forms. You must check the final details and approve any submission. Some portals require you to submit personally.'),
        ('Where can I find official documents?', 'On the Resources page, select Engineering, Medical or MBA and search for your exam. Check the year on the PDF and open the publisher page for corrections. For country guides and visa links, select Study abroad.'),
        ('How do I change or cancel a request?', 'Use Contact us and choose Cancellation or refund. Include the service name and the email used for your original enquiry.')]),
    'privacy-policy': ('Privacy Policy', 'This page explains what AdmitAtlas records when you use the site and how to contact us about your information.', [
        ('Details you submit', 'Counselling and service forms collect your name, phone, email, study preferences and consent. Application requests may include your course, institution and intake. Contact requests include your name, email, topic and message. We record when requests arrive.'),
        ('Why we use your information', 'We use these details to respond, prepare quotes, provide requested assistance and handle changes, complaints or privacy requests. Submitting an enquiry does not send an application to a university.'),
        ('Storage and access', 'The website saves form submissions in a server database for review through the admin dashboard. Records remain until deleted. There is no automatic expiry for enquiries. Avoid sending identity documents, passwords or bank details through these forms.'),
        ('Your device and external websites', 'Your browser can store your preferred destination, wallpaper, checklist, game scores and guide position. Clear site data to remove them. This does not remove enquiries. External websites have their own privacy policies.'),
        ('Students under 18', 'Please ask a parent or guardian to contact us on your behalf before sharing personal information.'),
        ('Your choices', 'Use Contact us and choose Privacy request to ask for access, corrections, deletion or withdrawal of consent. Include the email used for your enquiry. We may need to verify your identity or retain records where required by law.')]),
    'terms': ('Terms of Service', 'These terms describe how to use AdmitAtlas guides, counselling and application support.', [
        ('Guidance and outcomes', 'AdmitAtlas provides independent guidance. Universities, examining bodies and government authorities decide admissions, scholarships and visas. No rank, seat, job or visa is guaranteed.'),
        ('Your responsibilities', 'Use accurate information and documents you have permission to share. Check eligibility, fees and deadlines with the issuing authority. If you are under 18, involve a parent or guardian.'),
        ('Application assistance', 'Review all work before submission. A request for help does not authorise anyone to sign declarations or submit forms without your approval. Follow the institution’s rules on third-party help.'),
        ('Quotes and payments', 'An enquiry creates no payment obligation. Before agreeing to a paid service, confirm its scope, price, delivery date and cancellation terms in writing. Fees charged by institutions or authorities are separate.'),
        ('Use of the website', 'Do not impersonate others, submit false records or interfere with the site. Budget tools provide estimates. Actual costs and exchange rates may differ. External documents remain subject to their publishers’ terms.'),
        ('Questions and disputes', 'Contact us with the service name, relevant dates and the resolution you are seeking. These terms do not limit rights provided by applicable law.')]),
    'cancellation-refund': ('Cancellation & Refund', 'Use Contact us to cancel an enquiry, change a scheduled service or request a payment review.', [
        ('Enquiries and appointments', 'Sending a request on this website does not charge you. To withdraw an enquiry or reschedule, select Cancellation or refund and include the original booking details and your preferred change.'),
        ('Paid services', 'If you agreed to a separate paid service, check your written quote or agreement. Refund eligibility and amounts depend on the agreed terms, work already delivered and applicable law. A cancellation request does not automatically issue a refund.'),
        ('Duplicate charges or missing services', 'Include the service, payment date, amount, reference number and what went wrong. Never send a password, OTP, PIN, full card number or banking credentials. Ask for confirmation of the outcome, refund method and expected timing.'),
        ('Third-party payments', 'For fees paid directly to a college, examination authority or visa provider, follow that organisation’s refund process. Contact the recipient promptly because its deadlines may differ.')])
}
paths = ['/'+slug+'/' for slug in pages]
footer = '<footer class="atlas-footer" aria-label="Information and support">' + ''.join(
    f'<a href="/{slug}/">{escape("FAQs" if slug=="faq" else title)}</a>' for slug,(title,*_) in pages.items()) + '</footer>'
form = """
<form id="support">
<label>Name<input name="name" autocomplete="name" minlength="2" maxlength="80" required></label>
<label>Email<input name="email" type="email" autocomplete="email" maxlength="254" required></label>
<label>Topic<select name="topic"><option>Admissions</option><option>Application help</option><option>Services</option><option>Cancellation or refund</option><option>Privacy request</option><option>Feedback</option></select></label>
<label>Message<textarea name="message" minlength="10" maxlength="1500" rows="5" required></textarea></label>
<small>Leave out passwords, payment credentials and identity documents.</small>
<label><input type="checkbox" name="consent" value="yes" required> I agree to AdmitAtlas storing my request and contacting me about it. <a href="/privacy-policy/" target="_blank">Privacy Policy</a></label>
<button class="planner">Send message →</button><output role="status"></output>
</form><script src="/contact.js"></script>"""

def register(slug, title, intro, sections):
    body = ''.join(f'<section><h2>{escape(h)}</h2><p>{escape(p)}</p></section>' for h,p in sections)
    action = form if slug=='contact' else '<a class="planner" href="/contact/">Contact us →</a>'
    @router.api_route('/'+slug+'/', methods=['GET','HEAD'], include_in_schema=False)
    def page():
        return HTMLResponse(f'''<!doctype html><html lang="en-IN"><meta charset="utf-8"><link rel="icon" type="image/png" href="/favicon.png">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)} | AdmitAtlas</title><meta name="description" content="{escape(intro)}">
{social_schema(SITE+'/'+slug+'/',title,intro,{'contact':'ContactPage','about':'AboutPage'}.get(slug,'WebPage'))}
<link rel="canonical" href="{SITE}/{slug}/"><link rel="stylesheet" href="/reading.css"><link rel="stylesheet" href="/support.css">
<header><a href="/"><img src="/icon.png?v=fox" width="36" height="36" alt="" style="vertical-align:middle"> AdmitAtlas</a><a href="/resources/">Official resources</a></header>
<main><div class="windowbar"><strong>AdmitAtlas</strong><a id="close" href="/" aria-label="Close">×</a></div>
<article><h1>{escape(title)}</h1><p>{escape(intro)}</p>{body}{action}</article>{footer}</main></html>''')

for slug, data in pages.items():
    register(slug, *data)

# What is OAuth and OAuth 2.0?

**OAuth (Open Authorization)** is an `authorization framework` that allows one application to `access a user's resources from another application` securely, without asking the user to share their password.

**Workflow** -

Suppose your e-commerce application wants to access a user's Google Drive files.
1. User clicks "Connect Google Drive".
2. Google asks the user for permission.
3. User grants permission.
4. Google provides an Access Token.
5. Your application uses that token to access the permitted Google Drive resources.


- `OAuth 1.0`: Original authorization protocol.

- `OAuth 2.0`: Main concept is same as OAuth 1.0 But It is a **Redesigned authorization framework** with a simpler, easy Client Integration and more flexible approach.

------------

# What is OpenID Connect (OIDC)?

OAuth 2.0 is an authorization framework, not an authentication protocol by itself.

OpenID Connect (OIDC) is an authentication protocol (identity layer) built on top of OAuth 2.0. It verify User Identity.

It introduces an important token called an `ID Token`. This token tells your application who authenticated. Your backend verifies the token's signature and claims before trusting this information.

**For Google Login implementation, use OAuth 2.0 Authorization Code Flow with OpenID Connect.**

----------------

# Google Login in your application

## Google Setup

Step 1: Create a Google Cloud project on Google Cloud Console.

Step 2: Create OAuth Client ID. 

- Inside Google Auth Platform, Create a Client.
- Configure the Authorized redirect URI. This is the backend endpoint where Google will send the authorization response. (Important Step)
```
http://localhost:8000/auth/google/callback
```

Step 3: Google will generate two credentials:

**Client ID** - Identifies your application to Google.

**Client Secret**(Keep private) - Used by the backend during the token exchange. Never expose this.

## Login 

Create a Google Login button yourself & bind click event - 

```js
loginWithGoogle() {
  window.location.href =
    'http://localhost:8000/auth/google/login';
}
```

## Flow -  

1. User clicks the Google button.
2. Application (Angular / React) redirects the browser to your backend.
3. Backend constructs Google's authorization URL using your Client ID, redirect URI, scopes and security parameters.
4. Backend redirects the browser to Google Login page.
5. Google displays its login/consent screen.
6. User selects their Google account and authorizes the application.
7. Google redirects the browser back to your backend callback URL with an authorization code.
8. Backend exchanges that code for tokens and validates the user's identity.
9. Backend creates your application's session.

-----------------

# Implement Multiple Social Logins in Application

You want Login with  `Google, Facebook, Github, LinkedIn` in your application.

## Approach 1 - Register the application with each provider

Create OAuth/OIDC application credentials in Google, Facebook, LinkedIn developer portals. Each Provider will give you Client Id, Client Secret and Redirect URI Configuration.

User clicks on Selected Provider Login button. Request will go to backend. Below are URL examples   
```
/auth/login/google
/auth/login/facebook
/auth/login/linkedin
```

Backend redirects to the selected provider. The user authenticates directly with Google, Facebook, etc.

Provider redirects back with an authorization code.

Backend validates the user's identity And Create an application session.

## Approach 2 - Centralized Identity Provider (IdP)

Your Web application and backend integrate with `one central identity platform`. That platform manages connections to the different social login providers.

This is called **Identity Federation**.

### Popular centralized identity platforms

**Auth0** - Cloud-based identity platform. Supports Google, Facebook, LinkedIn, Yahoo and many other providers. 

**Amazon Cognito** - AWS-managed authentication service with social login integration.

**Keycloak** - Open-source solution that you can self-host. Supports social login and identity brokering.

**Okta** - Enterprise identity platform with social identity provider integration

### Do you still need to register with Google and Facebook?

Yes. This is an important distinction.

Even if you use Auth0 or Cognito, you `generally need to register your application with each social provider` and obtain its Client ID and Client Secret.

However, you configure those credentials inside the centralized identity platform rather than implementing each provider's authentication flow yourself.

### Complete workflow

Let's assume you are using **Auth0 as your centralized identity platform**.

You do NOT need to implement separate Google and Facebook authentication APIs in your application. Auth0 handles the provider-specific authentication flow.

1. **Register your application with Auth0.** You get an Auth0 Client ID, Client Secret (for confidential backend clients), and configure your application's callback URL.
2. **Configure social providers inside Auth0.** Enable Google, Facebook, LinkedIn, etc. You may need to register your application with each provider and enter its Client ID and Client Secret into Auth0.
3. **User opens your Angular application.** You display separate buttons:
   - Login with Google
   - Login with Facebook
   - Login with LinkedIn
4. **User clicks Login with Google.** App redirects the user to the same Auth0 authorization endpoint, specifying Google as the selected connection.

   For example:
   ```
   https://YOUR_DOMAIN/authorize
       ?client_id=YOUR_CLIENT_ID
       &connection=google
       &response_type=code
   ```
5. **Auth0 receives the request.** It identifies the selected provider as Google and redirects the user to Google's login screen.
6. **User authenticates with Google.** Google sends the authorization response back to Auth0.
7. **Auth0 validates the response.** It handles the provider-specific token exchange and identity verification.
8. **Auth0 redirects the user to your application's callback URL.** It provides an authorization code.
9. **Your application/backend completes the Auth0 authorization flow.** It obtains the appropriate tokens or establishes the application session.
10. **User is logged in.** Your application uses the authenticated session to access protected backend APIs.

------------

# Google Identity Services (GIS)

Google provides a `JavaScript library` called Google Identity Services (`GIS`).

Google GIS allows the frontend to communicate directly with Google for authentication, but you should still have a backend in a production application.

Step 1: Add the script in index.html

```html
<script src="https://accounts.google.com/gsi/client"
        async defer></script>
```

Step 2: Create a placeholder in your Login page HTML
```
<div id="google-button"></div>
```

Step 3: Initialize Google button in Angular TypeScript or React.
```js
// It tells Google: Render the official Google login button inside this particular HTML element.

google.accounts.id.renderButton(
  document.getElementById('google-button'),
  { theme: 'outline', size: 'large' }
);
```

### Google GIS flow

1. User clicks the Google login button.
2. Google GIS handles the authentication interaction.
3. Google `returns an ID Token (credential) directly to Web app`.
4. Application sends that ID Token to your backend.
5. Backend verifies the token's signature, issuer, audience and expiry.
6. Backend identifies or creates the user in its database.
7. Backend creates your application's session and returns a secure session cookie.

----------

# Design a secure frontend architecture for an enterprise Angular application.

Suppose you are building an e-commerce application that handles:
- User login and authentication.
- Payment information.
- User profile and personal details.
- Multiple backend APIs.
- Multiple Angular Micro Frontend.

**How would you secure the frontend application against XSS, CSRF, token theft and unauthorized API access?**

### 1. Authentication and session management

For an enterprise Angular application, I'd recommend:

> Angular + BFF (Backend for Frontend) + Backend authentication service + HttpOnly session cookie.

#### Login flow

1. Angular sends login request
2. BFF calls Authentication Service & Auth service validate credentials
3. Authentication Service issues tokens - `Access Token (JWT)` and `Refresh Token`
4. BFF creates a `session`
  - BFF stores session information in Redis, including the user's identity and, if needed, the access   
   and refresh tokens. Tokens should be protected at rest.
5. BFF sends a session cookie with HttpOnly, Secure and SameSite settings.
6. Browser automatically attaches the session cookie with subsequent request.

```
Set-Cookie: sessionId=xyz123;
HttpOnly;
Secure;
SameSite=Lax;
Path=/
```

### 2. Refresh token mechanism

- Access token and refresh token are stored server-side.
- BFF uses the refresh token to obtain a new access token. 
- Refresh only when the access token is close to expiry or has expired.

### 3. CSRF protection

Suppose user logs in to an e-commerce application. The browser stores an authentication cookie.

Now imagine the user visits a malicious website while still logged in.

That website might try to trigger a request to your e-commerce application. Because cookies are automatically attached by the browser in eligible requests, the malicious website may cause an authenticated action.

This is called **Cross-Site Request Forgery (CSRF)**.

How to prevent it - Use multiple protections:

**A. SameSite cookie** -  `SameSite=Lax`

**B. CSRF token** - The backend generates a CSRF token and makes it available to the frontend. Angular sends it in a custom header. Backend validates the token before processing the request.
```
X-CSRF-Token: abc123
```

### 4. XSS (Cross-Site Scripting) protection

Suppose an attacker submits this content in a product review:
```html
<script>
  alert('Your session is compromised');
</script>
```
If your application renders this content unsafely, the browser may execute the malicious JavaScript.

**How to prevent XSS**

1. Angular's template interpolation automatically escapes ordinary text.
3. Avoid using innerHTML with untrusted content.
4. Don't bypass Angular sanitization without a carefully reviewed reason.
5. Validate and sanitize rich HTML content on the backend using an appropriate HTML sanitizer.
6. Implement Content Security Policy (CSP).

### 5. Payment security

For payment integration, `use a trusted payment gateway` such as Razorpay, Stripe or PayPal.

> Application send Payment Request - Backend - Transfer to Payment Gateway - Gateway process it - Backend verify result - Backend update order status.

Also, avoid storing card numbers, CVV or other sensitive card data in your application. Use gateway-hosted/tokenized payment methods and follow applicable PCI DSS requirements.

### 6. Securing Micro Frontend

You should not independently implement login and token management inside every MFE.

#### A. Centralized authentication

- Shell/BFF manages the authenticated session.
- All MFEs use the same application session through the browser cookie.

#### B. Centralized authorization

Shell can share the user's permission information with the MFEs.

#### C. MFE-specific security

Every MFE should also follow these rules:

- Don't expose secrets in frontend environment files.
- Validate navigation and inputs.
- Use secure dependency versions.

#### D. Shared libraries

You can maintain a shared Angular security library containing:

- Auth state service.
- Permission service.
- Common route guards.
- Common HTTP utilities.

### 7. Unauthorized API access – RBAC

Angular can `use route guards` to prevent unauthorized navigation. But backend authorization is mandatory.

For example, a customer should not be able to retrieve another customer's order simply by changing the order ID in the URL.

### 8. API security and BFF

The BFF's primary security benefits are:
- Keeps OAuth access and refresh tokens server-side.
- Applies authentication and authorization before forwarding requests.
- Can enforce rate limits and request validation.
- Can reduce the number of backend services directly exposed to the browser.

### 9. Caching and sensitive data

- Can use Redis / CDN for public product Catalog
- Cache is for Product Categories
- Cache for User profile and Cart Information
- Avoid Cache for payment details
- Use server side session storage for authorization and session data

### 10. Security headers and dependency management

Finally, implement security at the infrastructure and application levels.

Important HTTP security headers include:
- `Content-Security-Policy (CSP)`: Restricts where scripts, styles and other resources can load from.
- `Strict-Transport-Security (HSTS)`: Forces HTTPS connections.
- `X-Content-Type-Options`: Helps prevent MIME-type sniffing.
- `frame-ancestors`: Restricts which websites can embed your application in an iframe.

---------------

## Follow Up Questions - 

### Suppose the user's session is valid in Redis, but the JWT access token stored in that session has expired. What will yo do?

Note - Normally the user should not be logged out just because the access token expires.

1. When Angular sends request with session cookie.
2. BFF retrieves session and checks access-token expiry.
3. BFF calls Authentication Service using refresh token.
4. Authentication Service validates and returns new tokens & rotational refresh token as well.
5. BFF updates tokens in Redis.
6. BFF continues the original API request using the new access token.
7. Angular receives the API response. No additional login required.

**But there are some scenarios where User required Re-Login** -

- User logged out from another device and the session was invalidated.
- Authentication service rejects the refresh request (might be server failure, user disabled etc).

In those situations, `BFF invalidates the session and asks the user to login again`.

---------------

## If same User login from diff - diff devices (tablet, mobile, Browser 1, Browser 2). How login and session will work?

> Same user - 4 Devices - 4 Request to backend - 4 Separate tokens -  4 Session creates

- Each device sends its own login request to the BFF.
- The Authentication Service validates each request independently.
- If Assuming all four requests are valid, authentication succeeds `four` times.
- Four Sessions will be created, Each device gets its own session. `S01 user1 Desktop, S02 user1 Mobile..`
- Each browser/device receives its own session cookie.
- If Request comes from S01 Desktop - BFF uses the corresponding access token to call the required backend API.
- If User logout from Mobile only - BFF invalidates that mobile session only, rest remains active.

**If Business requires to logout all** -  then A separate "`Log out from all devices`" feature can invalidate all sessions associated with that user ID.

-----

## If same user tries to login from Same Browser's 5 tabs at the same time and there is no any existing session created?

BFF does not automatically know that these five requests belong to the same user or browser before authentication.

If all five credentials are valid, the authentication service `could issue five sets of tokens`, and BFF could `create five sessions`.

So yes, **without additional coordination, duplicate sessions are possible**.

BFF can check Browser, IP address, User-agent, Browser / device characteristics but these are not reliable identifiers of a browser session.

And BFF can recognize User ID only after successful authentication.

#### How would I handle this in a production application?

In production, I would use `browser-level coordination` with **Web Locks** and **BroadcastChannel** to avoid simultaneous login attempts from multiple tabs.

With above, I would `also implement server-side idempotency at the BFF` using a unique login-attempt key stored in Redis.

**Browser Flow -**

- One Tab acquires a WebLock.
- It send request to BFF, BFF authenticate and create session.
- Browser receive this session.
- Tab broadcast this session 'LOGIN_SUCCESS' using BroadcastChannel.
- Other tabs receive the message and check their session through the BFF.

One thing to notice that Browser check only for `lock name`, not the user account.

If from One tab User1 login and from second tab User2 Login, so both will request for same lock.

The browser does not know that User1 and User2 are different users. It only knows that both are requesting the same lock.

------------------

## Suppose Two Different Users login to same Browser's Multiple tabs. Then how login scenario will work?

`Multiple tabs share the same cookies` for the application origin. Therefore, if John logs in from Tab 1 and David logs in from Tab 2, setting a new session cookie for David can replace John's cookie in the shared browser cookie jar.

You cannot maintain two independent authenticated identities for the same cookie scope in separate tabs simply by creating two sessions in Redis.

If Genuinely Require by Business then It needs a different **identity-isolation design**.

Example -  You cannot login your two Facebook account Or Gmail account in same Browser.

Gmail provides A feature to `Add Another Account` that is exactly a identity-isolation design.

Gmail supports multiple authenticated accounts in the same browser `by maintaining account-specific authentication contexts` rather than relying on one global application session.

--------------------

## What is meaning of CSP (Content Security Policy)?

(CSP) is a browser security mechanism that helps protect your application against Cross-Site Scripting (XSS) and other content-injection attacks.

It allows - Only execute scripts from sources that I trust. Block scripts from unknown or unauthorized sources.

For example, your backend sends this HTTP response header:
```js
Content-Security-Policy: default-src 'self'; script-src 'self'
// By default, load resources & Execute JavaScript only from your own origin.

// When URLs are defined you can pass like below - 
Content-Security-Policy:
  default-src 'self';
  script-src 'self' https://www.googletagmanager.com;
  connect-src 'self' https://api.example.com;
  img-src 'self' data: https://images.example.com;
  frame-src https://payment.example.com;
  object-src 'none';
```
--------------

# Large File Upload Architecture

Suppose you are building an enterprise Angular application where users need to upload large files 5 GB.

How would you design a file upload system that supports:
1. Upload progress tracking.
2. Pause and resume.
3. Retry if the network fails.
4. Uploading multiple files simultaneously.
5. Handling server failures without restarting the entire upload.
   
**Explain your architecture and the Angular-side implementation approach.**

### Asynchronous upload architecture

For a 5 GB upload, I would use an `asynchronous upload architecture`.

Generally we know that Web Worker runs JavaScript in a background thread, separate from Main thread So delegate Heavy task to Web workers. But Keep in Mind Web workers can help with Heavy CPU Computation tasks. 

But for this Case Uploading large file We `don't need Web Worker`.

Browser `fetch()` and Angular `HttpClient` network operations are asynchronous. They don't block the main JavaScript thread while waiting for network responses.

### Navigation to other screen while uploading -

if we want an upload to continue while the user navigates between routes, `keep the upload service at the root application` level rather than inside an individual page component.

Otherwise, navigating away could destroy the component and unsubscribe from its upload requests.

### Chunking Based Upload Strategy

Angular (JavaScript) creates the chunks in the browser and sends those chunks individually for upload instead of sending whole 5 GB file.

JavaScript divides files into chunks using **native slice() API**.
```js
const file = event.target.files[0]; // Get file
const chunkSize = 10 * 1024 * 1024; // 10 MB of Chunk size

for (let start = 0; start < file.size; start += chunkSize) {
  const end = Math.min(start + chunkSize, file.size);

  const chunk = file.slice(start, end);

  // Upload this chunk
}
```

1. First create `[POST] upload/initiate` end point, that will take total Chunks in body. Backend creates an upload session and a temporary directory with Id on the server and returns that UPLOAD_ID & total chunks. 
2. Second Create a Chunk Upload Endpoint `[PUT] /api/uploads/{upload_id}/chunks/{chunk_number}`
3. Frontend will call this put api with first chunk of 10 MB.
4. Backend (Python) will receive that chunk, write this and return status `success` with chunk_number.
5. Frontend receives the response and marks chunk 1 as completed then send next chunk.
6. The upload process continues until all chunks are uploaded.

### Now There are 2 ways to writing file on Server -

#### Approach A - Write in single file

Create one temporary file and append incoming chunks to one file.

**Problems -**

**Simultaneously Upload Issue**

- Simultaneously chunks upload will be a problem if we use mergeMap with concurrency parameter.
- Because Imagine chunk 3 reaches the server before chunk 1 & Backend append those as they arrive.
- So final file output could be corrupt.

**Retry and resume**

- Suppose chunks 1, 2, 3 and 4 have been uploaded, but chunk 5 fails.
- If we append chunk 5 again after a retry, we must ensure we don't accidentally append duplicate data.
- With one file, we need additional metadata to track completed chunks and their byte ranges.
- 
#### Approach B - Create Separate chunk files and Combine at last

- Once a chunk arrives, Backend will create a `separate file with chunk_name` like chunk_1, chunk_2 and save in that temporary folder.
- Support parallel upload, No any problem of Chunk order If we do multiple chunk upload at once.
- Easy Retry of chunk and Resume. Because we can simply update whole chunk_name file in retry.
- But this need one more step of Combining all chunks file in One.

**NOTE** - If We need simplest implementation and are comfortable uploading chunks sequentially, Can choose Approach A.

### Pause and Resume

1. User click on Pause button, Stop sending new chunks
2. We need to preserve information in Map at Frontend side of Upload_Id, total chunks and successfully uploaded chunks.
3. Once resume, First Identify which chunks are already uploaded.
4. Verify from Backend as well to match for successful uploaded chunks.
5. Then Upload only the missing chunks.

### Upload Progress

To show upload progress in Angular, we need to track how many bytes have been successfully uploaded.

We can calculate uploaded percentage by `(total chunks / uploaded chunks) / 100`

For live progress, Angular `HttpClient supports upload progress` events using `reportProgress: true` and `observe: 'events'`.

-----------------

# Upload File to Azure Cloud Storage

1. Frontend sends an initiate-upload request to Backend (Python).
2. Backend validate request and Generates a unique Blob name, for example `uploads/user123/abc123/video.mp4`.
3. Backend connects to Azure Blob Storage using Azure credentials.
4. Generates a **short-lived SAS (Shared Access Signature) URL** with restricted permissions.
5. Backend returns upload information to Frontend.
```json
{
  "uploadId": "upload-123",
  "blobName": "uploads/user123/abc123/video.mp4",
  "sasUrl": "https://storageaccount.blob.core.windows.net/container/video.mp4?<SAS_TOKEN>",
  "chunkSize": 10485760
}
```
6. Frontend divides the file into chunks. (We have seen this above)
7. Azure terminology: These chunks are called `blocks`, and the upload process uses `Azure Block Blob operations`.
8. Frontend uploads blocks directly to Azure. You can upload multiple blocks in parallel, and retry failed blocks.
9. Frontend tracks upload progress.

#### What is SAS?

Azure provides a specific URL structure and a security mechanism called `Shared Access Signature (SAS)`.

There are two separate things:
1. `Blob URL`: The address where the file will be stored in Azure.
2. `SAS token`: A temporary security token that grants restricted access to that Blob.
  
Python combines them to create the `complete SAS URL`.

Azure Blob URLs follow a predefined structure:
```
https://<storage-account>.blob.core.windows.net/<container>/<blob-name>

Ex -  https://mystorage.blob.core.windows.net/videos/video1.mp4

blob.core.windows.net	- Azure Blob Storage endpoint
```

**SAS URL has an expiry time** defined when Python generates it.

### Understand BlobName

Blob name is the `unique name`(including its optional path) that Python assigns to the file inside an Azure container.

Python can generate a unique Blob name:
```py
import uuid
blob_name = f"uploads/{uuid.uuid4()}/video.mp4"

# uploads/550e8400-e29b-41d4-a716-446655440000/video.mp4
```
The complete Blob URL becomes:
```
https://mystorage.blob.core.windows.net/videos/uploads/550e8400-e29b-41d4-a716-446655440000/video.mp4
```

#### Why do we create this extra file path (uploads/12345) in blob name?

Suppose two users are uploading a file that have same name like video.mp4. If Python uses only video.mp4 as the Blob name, different users target the same Blob and one could overwrite the other.

Instead, Python generates unique names.


### Upload File 

Frontend `sends HTTP requests directly to Azure`, not to Python, for every chunk.

It calls **Azure's Put Block API**, passing the SAS URL, a unique block ID, and the chunk data.

The request looks conceptually like this:
```js
PUT https://mystorage.blob.core.windows.net/videos/video.mp4
    ?<SAS_TOKEN>
    &comp=block
    &blockid=<BASE64_BLOCK_ID>

Request Body:
    <Binary data of Chunk 1>
```
- `PUT`: Upload operation.
- S`AS URL`: Identifies the exact Blob and provides authorization.
- `comp=block`: Tells Azure that we are uploading a block.
- `blockid`: Unique identifier for this block.
- `Request body`: Actual binary data of the chunk.

Note - You can upload chunks sequentially or in parallel. Parallel uploads are generally preferable for large files, with a controlled concurrency limit.

### Azure receives chunk

Azure validate SAS token, validate request and then, `Azure stores the block as an uncommitted block`.

For a successful Put Block request, Azure typically returns: `HTTP 201 Created`.

Frontend receive this success response and proceed to upload next chunk.

### How do we implement this in Angular?

For production, I recommend using the official **Azure JavaScript SDK** rather than manually constructing REST URLs.
```bash
npm install @azure/storage-blob
```
`import { BlockBlobClient } from '@azure/storage-blob';`

### Upload Progress

This step is same as we discussed earlier, Calculate percentage by total chunks vs uploaded chunks.

### Pause and Resume

When the user clicks Pause, Stop scheduling new block uploads. Preserve the successfully uploaded block IDs.

When Resume, Identify blocks that haven't been successfully uploaded. Upload only those blocks.

### Once all chunks uploaded

Azure has received all the blocks, but they are still `uncommitted`.

Angular must call: `await blockBlobClient.commitBlockList(blockIds);`

This tells Azure to combine the uploaded blocks in the specified order and commit them as one final Blob.

### Notify Backend

After Angular successfully commits all blocks in Azure, it `must notify the Python backend` so that Python can verify the upload and update the database.
```
POST /api/uploads/upload-123/complete
```

Python uses Azure Credentials to connect to Azure Blob Storage and verify Blob. After successful verification, Python updates the upload record.

## Follow up Question -  Suppose SAS URL expires during upload?

1. Frontend will receive error from Azure for token expired.
2. Frontend will call Backend `refresh-SAS endpoint` to generate new SAS URL for the same blob name.
3. Backend generate it and send to Frontend.
4. Frontend continues uploading.
   
-----------------------------

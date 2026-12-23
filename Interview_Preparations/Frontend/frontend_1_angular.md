## What is Micro Frontend architecture, and why do we use it?

Micro Frontend is an `architectural approach` where we divide a large frontend application into smaller, independent applications based on business domains.

For example, Product, Cart, Checkout and Orders can be separate Remote applications, integrated through a central Shell (Host) application.

**Key benefits:**

1. Independent development and deployment.
2. Separate team ownership.
3. Better maintainability and scalability.
4. Independent testing and release cycles.
5. Reduced dependency between different business domains.

------

## How does the Shell application load a Remote application in Angular?

We can achieve this `using Module Federation`.

Module Federation allows us to integrate independently built Angular applications at runtime.

We have a Shell (Host) application and multiple Remote applications, such as Product, Cart and Orders.

The Remote application `exposes` specific Angular components or routes through its `federation configuration`. The Shell application consumes those exposed modules using the `Remote application's entry file, generally remoteEntry.js`.

When the user navigates to a particular route, the Shell dynamically loads the corresponding Remote module using dynamic imports.

For example, when the user navigates to /products, the Shell loads the Product Remote and renders its exposed component or routes.

This allows each Remote application to be developed, built and deployed independently."

**There are two commonly discussed federation approaches:**

1. `Webpack Module Federation` – based on Webpack 5.
2. `Native Federation` – uses `native JavaScript module loading and import maps`, commonly used with modern Angular tooling.

---

## What is the difference between Angular Lazy Loading and Micro Frontend architecture?

**Angular Lazy Loading**

Lazy Loading is a technique used to load feature modules, components or routes only when required, instead of loading everything during the initial application load.

**Micro Frontend Architecture**

Micro Frontend is an architectural approach where we divide a large frontend application into multiple independent applications based on business domains.

--------------

## What are the different approaches to implementing Micro Frontends in Angular?


**1. Webpack Module Federation**

Widely used approach
- Introduced with Webpack 5.
- Allows independently built applications (Host and Remote) to share and consume modules at runtime.
- Remote applications expose Angular components, modules or routes.
- Shell application consumes them using remoteEntry.js.
- Supports sharing dependencies such as Angular, RxJS and other libraries.
Example: Shell loads Product Remote when the user navigates to /products.

**2. Native Federation**

- A modern alternative `based on native JavaScript ES Modules and Import Maps`.
- Does not require Webpack Module Federation.
- `Uses browser-native module loading capabilities`.
- Supports sharing dependencies between independently deployed applications.
- Available through tools such as `@angular-architects/native-federation`.

Important: Native Federation is particularly relevant when working with modern Angular and its esbuild-based build system.

**3. Iframe-based integration**

- Each application runs inside its own iframe.
- Provides strong DOM and CSS isolation.
- Communication generally happens through window.postMessage().
- However, it introduces challenges around styling, navigation, authentication and user experience.

--------

## Communication between Micro Frontends

There are several ways to communicate between Micro Frontends.

| Approach                       | When to use                                     |
| ------------------------------ | ----------------------------------------------- |
| Shared Angular Service         | Share data using a common service               |
| RxJS Subject / BehaviorSubject | Publish and subscribe to events/data            |
| Signals                        | Reactive state sharing                          |
| NgRx Store                     | Centralized application state                   |
| Custom Events (Event Bus)      | Communication through browser events            |
| `window.postMessage()`         | Communication between iframe-based applications |
| URL / Query Parameters         | Share navigation-related data                   |
| LocalStorage / SessionStorage  | Persist and share simple data                   |
| Backend API                    | Share server-managed data                       |

## Shared Angular Service  

1. We `create a common Angular library` using Angular CLI, for example `ng generate library shared`.
2. We `put common` services, models, interfaces and utilities inside this library.
3. Shell and Remote applications `consume this shared library`.
4. We configure Module Federation to share this library as a singleton.
5. The Shell can emit data using Subject or BehaviorSubject.
6. Product and Cart can subscribe to the same Observable and receive the emitted data.

**Case 1: All applications are in the same Angular workspace (Monorepo)**

```
my-workspace/
│
├── projects/
│   ├── shell/
│   ├── product-remote/
│   ├── cart-remote/
│   └── shared/
│
├── angular.json
└── package.json
```

Step 1. Create the library: `ng generate library shared`  
Step 2. Build the library: `ng build shared`  
Step 3. Import it into Shell and Remote applications: `import { CommunicationService } from 'shared'`;  
Step 4. Configure Module Federation in the Shell and Remote configurations:
```json
shared: {
  'shared': {
    singleton: true
  }
}
```

**Case 2: Applications are in separate repositories**

```
shell-repo/
product-repo/
cart-repo/
shared-library-repo/
```

In this case:
1. `Create` the shared Angular library.
2. `Build` the library.
3. `Package it using npm`.
4. `Publish` it to a private npm registry (such as Azure Artifacts or GitHub Packages).
5. `Install` it in Shell and Remote applications:

Package.json file - 

```json
{
  "name": "@my-org/shared",
  "version": "0.0.1"
}
```

```
npm install @my-org/shared
```
Configure Module Federation to share `@my-org/shared`.

```json
shared: {
  '@angular/core': {
    singleton: true,
    strictVersion: true
  },

  '@my-org/shared': {
    singleton: true
  }
}
```

### If we change shared library then do we need re-build and re-install library again in shell and remote apps?

**Local development using npm link**

**npm link** creates a `symbolic link (symlink)` on your local machine, so two separate repositories can use the same local library without publishing it to npm.

This is `useful when the shared library and applications are in separate repositories`.

Steps:
1. Clone the shared library repository.
2. Build the library in watch mode: `ng build shared --watch`. This continuously builds the library whenever you change its source code.
3. Create a local npm link `inside the library's build output`: NPM registers this local package globally as a link on your machine.
```
cd dist/shared
npm link
```

4. Link it inside Shell and Remote repositories: `npm link @my-org/shared` - NPM creates a symbolic link in the application's node_modules directory that points to the locally registered package.

----------------------

## RxJS Subject / BehaviorSubject

1. **Shared Angular Service**: This is the `communication bridge between applications`. We create it inside our shared Angular library.

2. **Subject / BehaviorSubject**: These are RxJS mechanisms used inside that service to publish and receive data.

## Signals

Like Subject, we can also `use Angular Signals to manage and share` reactive state between the Shell and Remote applications.

------------------

## Share NgRx Store

We can `create a shared NgRx Store library`. (ng generate library shared-store). This library contains Actions, Reducers, Selectors, State Definations.

Build library - `ng build shared-store`

With creating library We need to ensure that Shell and Remote applications `access the same Store instance`.


If all applications and the library belong `to the same workspace`, You can import it directly.

```js
import { userUpdated } from '@my-org/shared-store';
```

For Seperate Repos - Build the library and publish it to a private npm registry.

**How does the same Store instance become available?**

1. Shell registers the root NgRx Store.
2. Shell loads the Remote through Module Federation.
3. Remote components use the Store injected from the host's Angular injector.
4. Remote dispatches actions and reads state from that same Store.

```js
bootstrapApplication(AppComponent, {
  providers: [
    provideStore({
      user: userReducer
    })
  ]
});
```

Remote components can then inject the Store:

```js
constructor(private store: Store) {}
```

-----------

## Custom event

The Shell `dispatches a browser event`, and the Remote listens for it.

```js
window.dispatchEvent(
  new CustomEvent('userUpdated', {
    detail: { name: 'Mohit' }
  })
);
```

Remote app - 

```js
window.addEventListener('userUpdated', (event: any) => {
  console.log(event.detail);
});
```

---------------------

## URL / Query Parameters

The Shell passes information through the URL.

For example: `/products?userId=101&role=admin`

The Remote reads those parameters.

This is useful for navigation context, filters, selected tabs, and shareable application state.

---------

## Backend API

Both applications communicate indirectly through the backend. This is useful when applications are independently deployed or need persistent shared data.

--------

## window.postMessage()

Useful particularly when applications are running inside separate iframes.

--------------


## Scenario Question - Angular HTTP Interceptor, RxJS shareReplay(1)

In an Angular application, Profile API has been implemented in three different components. How would you optimize the application so that the API request is sent to the server only once without making any changes to the existing component implementations?

### First Solution - Angular HTTP Interceptor

We can create a common HTTP Interceptor that intercepts outgoing HTTP requests. 

1. Check whether the API response is already available in the cache.
2. If available, return the cached response else call the server.
3. Store the response in the cache.

```js
@Injectable()
export class CacheInterceptor implements HttpInterceptor {

  private cache = new Map<string, HttpResponse<any>>();

  intercept(
    req: HttpRequest<any>,
    next: HttpHandler
  ): Observable<HttpEvent<any>> {

    if (req.method !== 'GET') {
      return next.handle(req);
    }

    const cachedResponse = this.cache.get(req.urlWithParams);

    if (cachedResponse) {
      return of(cachedResponse.clone());
    }

    return next.handle(req).pipe(
      tap(event => {
        if (event instanceof HttpResponse) {
          this.cache.set(req.urlWithParams, event.clone());
        }
      })
    );
  }
}
```

### Second way - Use service worker

Angular provides `ngsw-config.json`, where we can configure API caching.

```json
{
  "dataGroups": [
    {
      "name": "profile-api",
      "urls": [
        "/api/profile"
      ],
      "cacheConfig": {
        "strategy": "performance",
        "maxSize": 10,
        "maxAge": "1h"
      }
    }
  ]
}
```

**Problem In both above first and second approach-** 

Suppose all three components call the API at almost the same time. At that moment, the first API response hasn't arrived yet. Therefore, the cache is still empty. All three requests might reach the server.

To avoid this, we can also `cache the in-flight Observable`, so concurrent requests share the same HTTP request.

### Third and Important way - With in-flight Observable caching

We can use `RxJS shareReplay(1)`.

**In-flight Observable caching means** storing an ongoing `HTTP request Observable` so that if multiple components request the same API simultaneously, they can `share the same HTTP request` instead of triggering multiple server calls. We can achieve this using RxJS shareReplay(1).

With In Cache Interceptor we can do like below - 

```js
private cache = new Map<string, Observable<any>>();

intercept(req: HttpRequest<any>, next: HttpHandler) {

  if (req.method !== 'GET') {
    return next.handle(req);
  }

  const key = req.urlWithParams;

  const cachedRequest = this.cache.get(key);

  if (cachedRequest) {
    return cachedRequest;
  }

  const request$ = next.handle(req).pipe(
    filter(event => event instanceof HttpResponse),
    shareReplay(1), // use this
    catchError(error => {
      this.cache.delete(key);
      return throwError(() => error);
    })
  );

  this.cache.set(key, request$);

  return request$;
}
```

`shareReplay(1)`	- Replay the latest 1 value (Store the latest emitted value (one response))
`shareReplay(2)`	- Replay the latest 2 values

**For an HTTP API, we generally use shareReplay(1) because we usually need only the latest API response.**

-------------

# E commerce application system design

I would design a Flipkart-like e-commerce application using `Angular Micro Frontend architecture` with Module Federation.

Below are applications which I will create - 

1. `Shell / Container`: Main application responsible for loading and integrating Micro Frontend.
2. `Header & Navigation MFE`: Header, search bar, category navigation and cart icon.
3. `Product Catalog MFE`: Product listing, product details, filters, sorting, pagination and virtual scrolling.
4. `Cart MFE`: Cart details, quantity updates and price calculation.
5. `Checkout MFE`: Address, payment and order confirmation.
6. `Footer`: Could remain part of the Shell if it is relatively simple and shared across the application.

Note - **We should divide MFEs based on business domains and independent ownership, not simply based on individual UI components.**

Each MFE has its own Angular application, codebase or project boundary, build and deployment pipeline.

The Shell loads the exposed routes or components from these applications at runtime.

### Authentication

I would implement `centralized authentication in the Shell application`, preferably using a `dedicated Auth Service` or Authentication MFE.

The Auth Service can live in the Shell's core layer or a separately developed authentication library/service.

### Handling 1000 products on Product page

For handling 1,000 products, I would implement `server-side pagination` or `infinite scrolling`, `Angular CDK Virtual Scrolling`, `lazy-loaded images`, `OnPush` change detection and `trackBy` to optimize rendering.

### Communication

When a user adds a product to the cart, the Product MFE would dispatch an action to a `shared NgRx Store`, and the Header MFE would receive the updated cart count through a selector. 

This requires both applications to **use the same Store instance** through the host's injector.

### State management

**Each MFE can maintain its own local state**, and only the state that needs to be shared across multiple MFEs should go into the shared NgRx Store.

### Caching

**Where does each caching strategy fit?**

| Caching layer          | Purpose                                                   |
| ---------------------- | --------------------------------------------------------- |
| CDN                    | Cache public content and API responses closer to users.   |
| Backend / Redis        | Cache frequently requested data and reduce database load. |
| Angular Service Worker | Cache eligible responses in the browser.                  |
| In-memory cache        | Reuse responses during the current application session.   |

**Service Worker -**

Angular provides the @angular/service-worker package. > `ng add @angular/pwa`

A Service Worker **acts as an intermediary between the browser and the network**. It can intercept eligible network requests and serve cached responses when appropriate.

### Server-Side Rendering (SSR)

`We don't necessarily need SSR for every MFE`. We should identify which pages benefit from it.

**Application / feature     SSR requirement	Reason**
Product listing	            Recommended	SEO, faster initial content
Product details	            Recommended	Search engine indexing and product visibility
Home page	                  Recommended	SEO and initial loading
Header / Navigation	        Optional	Usually shared UI, not a major SEO target
Cart	                      Usually CSR	User-specific and authenticated content
Checkout	                  Usually CSR	Private, interactive transaction flow

**How does SSR work with Micro Frontend architecture?**

There are below two cases - 

- When a user `directly opens a product page` or refreshes it, (Full-page navigation to /product) -  SSR can generate the initial HTML.
- When a user `navigates from one MFE` to another using Angular Router, it is normally client-side navigation.

If we want SSR for those navigations too, we need a more advanced server/client navigation architecture. Angular SSR alone does not provide it automatically.

You could use full-page navigation for selected SEO-sensitive routes, but this causes a full document navigation.

**What about hydration?**

After SSR, the browser already has HTML containing product details. But that HTML is not automatically interactive.

Angular uses hydration to reuse the server-rendered DOM and attach the client-side Angular application to it.

**Configurations with Angular**

In Angular 19+, we `configure SSR rendering strategies using RenderMode` in `app.routes.server.ts`

`Install SSR` - ng add @angular/ssr  
`Configure render modes` - In app.routes.server.ts:  

```js
import { RenderMode, ServerRoute } from '@angular/ssr';

export const serverRoutes: ServerRoute[] = [
  {
    path: 'products',
    renderMode: RenderMode.Server  // SSR
  },
  {
    path: 'products/:id',
    renderMode: RenderMode.Prerender // SSG (HTML generated at build time and served as static files)
  },
  {
    path: 'checkout',
    renderMode: RenderMode.Client  // CSR
  },
  {
    path: '**',
    renderMode: RenderMode.Server
  }
];
```

**Question - Suppose we created Product detail page as SSG, then how data will be update of that page incase detail changes?**

`This is the main limitation of SSG.`

When we use RenderMode.Prerender, Angular generates static HTML at build time.

Example - 

Angular generates the product detail HTML with ₹70,000 price of a Phone.  
Later, the product price changes to ₹65,000 in the database.  
The already-generated HTML will still show ₹70,000.  

It won't automatically update just because the database changed.

**Solution in Angular** - We `need to rebuild and redeploy` to update the generated pages, or `use SSR` for frequently changing content such as product prices and availability.

### Does Angular support ISR natively?

**ISR (Incremental Static Regeneration)** -  It allows static pages to be regenerated periodically or when data changes, without rebuilding the entire application.

Angular's `RenderMode.Prerender does not currently provide Next.js-style ISR` with a built-in revalidate: 60 option.

If we need ISR type functionality then we can achieve s`imilar behavior using CDN caching, cache expiration, and a additional regeneration mechanism`.

----------------

# Autocomplete component Design

Design an optimized, reusable Autocomplete component that fetches suggestions from an API as the user types.

How would you handle 1,000+ matching records efficiently, including API calling strategy, debouncing, filtering, dropdown rendering, and performance optimization?

## 1. First, understand the complete flow

Suppose the user searches for a product.

**User types:** `iph`  
**Debounce – wait 300 ms**  
**Minimum character check** - Only call API if at least 2 or 3 characters are entered.  
**Call Search API** - `/api/products/search?q=iph&page=1&limit=20`  
**API returns matching suggestions** -Return 20 records instead of all 1,000.  

**Render dropdown**- Display suggestions with loading, empty and error states.  

### To Implement this in Angular we can use RxJS debounceTime() -

```js
this.searchControl.valueChanges.pipe(
  debounceTime(300), // Wait 300 ms after the last keystroke.  
  distinctUntilChanged(), // void API calls for the same consecutive search value.  
  filter(value => value.length >= 2), // Call API only when minimum characters are entered. 
  switchMap(value => this.searchService.search(value)) //Cancel the previous search subscription when a new search begins
).subscribe(results => {
  this.suggestions = results;
});
```

## How do we handle 1,000 records?

This is where we need to make an important architectural decision.

**Should we fetch all 1,000 records and display them in the dropdown?**

No. Ideally, we should not even fetch all 1,000 records.

We should implement **server-side pagination or result limiting**.

For example:

```
GET /api/products/search?q=iphone&page=1&limit=50
```

So even if 1,000 records match, we initially fetch only 50.

We can show a `View all results` option or load more suggestions when required.

## What if the API actually returns all 1,000 records?

Suppose the backend requirement forces us to receive all 1,000 records.

Now we have a frontend rendering problem.

We can use **Angular CDK Virtual Scrolling**.

Normally, Angular creates DOM elements for all 1,000 records.

With virtual scrolling, Angular `renders only the visible items` and a `small buffer`.

This reduces DOM rendering and improves scrolling performance.

## Other performance optimizations

For a production-ready reusable autocomplete component, I would also consider:

| Optimization                | Why?                                            |
| --------------------------- | ----------------------------------------------- |
| API response caching        | Avoid repeated calls for the same search term.  |
| `trackBy` / `track`         | Avoid unnecessary DOM recreation.               |
| `OnPush` change detection   | Reduce unnecessary component checks.            |
| Lazy loading images         | Avoid loading every product image immediately.  |
| Minimum character threshold | Avoid searching for very short terms.           |
| Keyboard navigation         | Support Arrow Up, Arrow Down, Enter and Escape. |
| Loading indicator           | Show feedback while API is executing.           |

----------

## How Virtual Scroll works?

Angular CDK Virtual Scrolling dynamically manages the DOM as the user scrolls.

When we scroll, elements that move outside the visible area are `generally removed from the rendered DOM`, and new visible elements are rendered with some items in buffer.

**Why keep Buffer** - The buffer helps avoid visible rendering delays.

Example - 
```
Item 1 to 10 are currently in Visible area. And 11 to 15 will be in buffer.
User scroll - 
11 to 20 items will be display in visible area And 1 to 10 will be removed.
Now user scroll back to top - 
Virtual Scroll CDK will pick items from the original data collection in JavaScript memory.
```

--------

# Question - Design a Real-Time Notification System

**Implementation Approach** -  

Only the Shell should maintain the real-time backend connection, and it should distribute notifications to the required MFEs.

I would **implement Server-Sent Events** because our notification system primarily requires one-way communication from backend to frontend.

I would `establish a single SSE connection from the Shell application` using the browser's `EventSource API`.

Whenever the backend generates an event, the Shell receives it and updates a shared Notification Service. The advantage is that we maintain only one SSE connection instead of opening separate connections from every MFE.

**Distribute notifications to all MFEs**

I would prefer a `shared Notification Service using Angular Signals`, provided all MFEs use the same Angular injector/service instance.

The Shell receives an SSE event and add this to notification shared service:
```js
this.notificationService.addNotification(notification);
```
The Header MFE reads the same Signal:
```js
notifications = this.notificationService.notifications;
```

If the MFEs have independent Angular root injectors, I would use a cross-application communication mechanism such as:
- Custom Event Bus using `window.dispatchEvent()`.

**How will the notification badge update in Header MFE?**

Once Header MFE will observe the Signal, it will update badge count (unread count) automatically.

When the user opens a notification or marks it as read, we c`all the backend API to update its read status` and update our local state.

**How will we handle thousands of notifications efficiently?**

We should not keep rendering thousands of notification records in the Header MFE.

`Keep only the latest notifications in memory` - For example, keep the latest 50 or 100 notifications in the Signal or Store.

`Store notification history on the backend` -  The backend database maintains the complete notification history.

When the user opens the notification panel, `fetch records using pagination`:
```
GET /api/notifications?page=1&limit=20
```

`Use virtual scrolling` - If the notification panel loads hundreds or thousands of records, use Angular CDK Virtual Scrolling to render only the visible items.

**What if the user goes offline? How do we ensure notifications aren't lost?**

This is the most important reliability aspect.

Remember: SSE is a real-time communication mechanism, but it is not a permanent notification storage system.

I would implement a `persistent notification history with reconnection and recovery`.

The backend stores every notification in the database. Each notification has a unique ID or sequence number. 

`SSE supports automatic reconnection` and the Last-Event-ID mechanism. The server can use that ID to resume delivery of missed events, provided it retains and implements replay logic.

------------

# Question - Design a large-scale Angular Dashboard

The dashboard has 10–15 widgets, such as sales, revenue, orders, customer analytics, and reports. Each widget loads data independently. Some APIs are slow, while others fail intermittently. Users can customize the dashboard by rearranging, adding, or removing widgets. The dashboard should perform well even with frequent data updates.

**How would you design the Angular architecture to handle this efficiently?**

### Important Approach 

Each dashboard widget should work independently. One slow or failed API should not block the remaining widgets.

### Loading 10–15 widgets independently

**What we cannot use - First Lets see those**

`Promise.all()` - is not the best choice here because it rejects when one of the promises rejects  
`Promise.allSettled()` - waits for every promise to settle, then gives you individual success/failure results.  
`RxJS forkJoin()` - useful when you want to coordinate multiple HTTP requests, but it also waits for all requests to complete.  

So Best approach is - **independent subscriptions using Angular HttpClient and RxJS**.

```js
widgets.forEach(widget => {
  this.dashboardService.getWidgetData(widget.id).pipe(
    retry({ count: 1, delay: 1000 }), // retries that particular API once.
    catchError(error => {
      this.updateWidgetError(widget.id, error);
      return EMPTY; // EMPTY completes the failed widget's stream without affecting others.
    })
  ).subscribe(data => {
    this.updateWidgetData(widget.id, data);
  });
});
```

### Handle UI Widget View

The UI can then handle three states independently:

- `Loading`: show a skeleton loader.
- `Success`: show the widget data.
- `Error`: show an error message with a Retry button.

When the user clicks `Retry`, call only that widget's API again. There is no need to reload the complete dashboard.

### Rearranging, adding and removing widgets

**Best library for rearranging** - `Angular CDK Drag and Drop`

```js
import { DragDropModule, CdkDrag, CdkDropList } from '@angular/cdk/drag-drop';
```

**For adding and removing widgets:**

- Maintain a widget configuration containing ID, type, title, position and data source.
- Provide an Add Widget option that lets users select from available widget types.
- Provide a Remove button on each widget.
- Persist the user's dashboard configuration in the backend.

### Handling frequent data updates

Updates are frequently from backend so we will use `SSE` approach. 

Backend sends an event when relevant widget data changes. Frontend identifies the widget using the event's widget ID. 

Angular Signals or NgRx update the corresponding UI reactively.

-------------

## Will we call 100 Apis for 100 Widgets at once?

### Concurrency limit

If we have 100 widgets, I `would not necessarily fire 100 API requests` simultaneously. I would introduce a request **concurrency limit**.

Suppose we have 100 widgets and set the maximum concurrency to 10. We can use `mergeMap() with a concurrency parameter`.

```
Operator	          Behavior
mergeMap()	        Executes requests concurrently
mergeMap(fn, 10)	  Maximum 10 concurrent requests
concatMap()       	Executes one request at a time
```
**Understand these three things:**

- `from(widgets)` converts the widget array into an Observable stream.
- `mergeMap() `subscribes to multiple inner API Observables concurrently.
- `10` means a maximum of 10 inner API requests can be active simultaneously.

NOTE  - As soon as one request completes, mergeMap() subscribes to the next widget's API.

### @defer and lazy loading

Without lazy loading: Angular creates all 100 widget components when the dashboard loads.  
With lazy loading: Initially, we load only the widgets that are immediately required.

### Approach: Angular @defer block

```html
<div class="dashboard">

  <!-- Loaded immediately -->
  <app-sales-widget />

  <!-- Loaded when required - Revenue widget loads when its placeholder enters the viewport -->
  @defer (on viewport) {
    <app-revenue-widget />
  } @placeholder {
    <div class="widget-skeleton">
      Revenue widget loading area
    </div>
  }

  @defer (on viewport) {
    <app-analytics-widget />
  } @placeholder {
    <div class="widget-skeleton">
      Analytics widget loading area
    </div>
  }

</div>
```

## How to make Widgets Configurable?

To make highly configurable enterprise dashboard, We will use **configuration-driven approach**.

The backend decides which widgets should appear, their order, type, name, description, API, configuration and loading priority (like "lazyLoad": true).

**One Limitation with @defer -**

There is one limitation: `Angular's @defer blocks are compiled at build time`. You `cannot` dynamically construct an @defer block based on a backend Boolean property. But you can use dynamic component rendering and Intersection Observer to achieve the same lazy-loading behavior.

**How do we render components dynamically?**

Angular provides `NgComponentOutlet` for this.

First, create a `component registry`:

```
widgetRegistry = {
  sales: SalesWidgetComponent,
  revenue: RevenueWidgetComponent,
  analytics: AnalyticsWidgetComponent
};
```

Then use the backend configuration:

```html
@for (widget of widgets; track widget.id) {
  <ng-container
    *ngComponentOutlet="
      widgetRegistry[widget.type];
      inputs: { config: widget.config }
    "
  />
}
```

**Implement lazy loading in case of Dynamically creating Component from backend**

For this I would use a `reusable app-widget-host component`.

Its responsibility is:
1. Receive widget configuration.
2. Check whether the widget should load immediately or lazily.
3. Detect when the widget becomes visible. - Use `IntersectionObserver` for viewport detection.
4. Use `ViewContainerRef` and `dynamic imports` to dynamically load the required component.
5. Pass the widget configuration to it.

```js
const componentLoaders = {
  sales: () => import('./sales-widget.component')
    .then(m => m.SalesWidgetComponent),
  // same other widget load
};
async loadWidget() {
  const component = await componentLoaders[this.widget.type]();
  const ref = this.viewContainer.createComponent(component);
  ref.setInput('config', this.widget.config);
}
```

-------------

# Question: Design an Angular application with a large, dynamic data table

You are building an enterprise Angular application that **displays 50,000+ records in a data table.**

Features - Pagination, Sorting, Filtering, Multiple Columns filter combined, Show hide columns, Can select multiple rows, Export Selected Rows to CSV. The table should perform well without freezing the browser.

### Handling 50,000+ records

I would implement server-side pagination. When the user moves to page 2, Angular requests the next 50 records.

### Server-side sorting and filtering

Instead of filtering the data in Angular, send the filters to the backend. Also send Selected Sorting Order and Sorting Column name.
```
GET /api/users?page=1&limit=50&department=IT&status=active&salaryMin=50000&sortBy=name&sortOrder=asc
```
**For multiple filters**, you can maintain `filter state` using Angular Signals, a service or NgRx.

Whenever filters change:
- Reset pagination to page 1.
- Call the API with the updated filters.
- Display the new results.

### Show/hide and rearrange columns

I would maintain a configurable column definition.

```js
columns = [
  { field: 'name', label: 'Name', visible: true },
  { field: 'email', label: 'Email', visible: false }
];
```

- For show/hide, provide checkboxes.  
- For rearranging columns, use Angular CDK Drag and Drop.

### Selecting rows across multiple pages

Suppose the user selects five `records on page 1`, `navigates to page 2` and selects another five. So need maintain a global Set of selected record IDs`.


### Export selected records to Excel or CSV

Send selected IDs to the backend, Backend generates the CSV or Excel file. Frontend downloads the generated file.

---------------------

# Question: Design a reusable Global Search system in Angular

You are building an enterprise application with multiple modules (Users, Products, Orders, Reports).

The requirement is to implement a global search functionality in the application.

**Requirements** - Search across multiple modules from a single search box, Display suggestions while the user types, Handle slow APIs, Allow users to navigate directly to the selected result, Support recent searches.

### Architecture

We would create `MFE` architecture to design this System. Where User, Products, Order and Reports will be Remote App.

I would `keep Header as a Shared Component directly inside Shell application`.

### Design Search Box

To design search box we need below components - 

- debounceTime(300), distinctUntilChanged
- filter() - allows only queries with at least three characters.
- switchMap() calls the search API (the previous inner subscription is cancelled when a new search term arrives)

### Unified search API

The unified Search API can query different backend services (Like user services, product services etc.) or a dedicated search index such as Elasticsearch/OpenSearch.

### Handling slow APIs and loading indicators

We can display Loader inside Dropdown Area while data is fetching. In case Error occurred, We can show Error Message below Search box.

### How many suggestions should we fetch?

For an autocomplete dropdown, I would generally start with 10–20 suggestions. Because Users generally want quick suggestions, not complete search results.

The backend handles searching across the modules and `returns the top 20 relevant results`.

For more results, provide a `View all results option` that navigates to a dedicated search results page. That page can support pagination, filters and sorting.

### Navigate to the correct MFE

To Route correct MFE application, the backend must return the `entity type and navigation information` along with the search result. Otherwise, the frontend won't know whether the result belongs to Users, Products, Orders or Reports.

```json
{
  "results": [
    {
      "id": "U101",
      "title": "John Smith",
      "type": "user", // it will help to identify Module
      "subtitle": "john@example.com",
      "route": "/users/U101" // Navigation route
    },
    {
      "id": "P201",
      "title": "John Player",
      "type": "product",
      "subtitle": "Sports Equipment",
      "route": "/products/P201"
    }
  ],
  "total": 2
}
```

### Implementing recent searches

I would store a search in recent history when the user selects a result, rather than every time they type a search term.

When the user focuses the search input without typing anything, We will call search-history api to get that data and show that in dropdown.

Provide a Clear History option.

Apply access control so users cannot retrieve other users' history.

--------------------
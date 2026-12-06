"""100% offline HTML fixtures adapted from ISOM 3400 course materials and original business scenarios."""

SAMPLE_HTML = """<!DOCTYPE html>
<html lang="en">
    <head>
        <title>Sample HTML Page</title>
    </head>
    <body>
        <h1>This is a heading.</h1>
        <p>This is a typical paragraph.</p>
        <p class="class-one">This is a paragraph of class "class-one".</p>
        <ol>
            <li>
                <a href="sample.html">The 1st item</a>
            </li>
            <li class="class-one">
                The 2nd item
            </li>
        </ol>
        <p id="unique-one">This is a paragraph with an ID of "unique-one".</p>
        <div class="col m-3 border class-one">
            This is a division.
            <a href="sample.html">link 2</a>
        </div>
    </body>
</html>
"""

CRITIC_REVIEWS_HTML = """<!DOCTYPE html>
<html lang="en">
<head><title>TV Series Critic Reviews</title></head>
<body>
<div class="content">
  <nav class="prev-next-paging__wrapper">
    <button class="js-prev-next-paging-prev btn prev-next-paging__button prev-next-paging__button-left">
      <span class="prev-next-paging__button-text">Prev</span>
    </button>
    <button class="js-prev-next-paging-next btn prev-next-paging__button prev-next-paging__button-right">
      <span class="prev-next-paging__button-text">Next</span>
    </button>
  </nav>

  <div class="review_table">
    <div class="row review_table_row" data-qa="review-item">
      <div class="col-xs-8 critic-info">
        <div class="col-sm-7 col-xs-16 critic_img">
          <img class="critic_thumb" src="/assets/default1.png" width="50px" height="50px">
        </div>
        <div class="col-sm-17 col-xs-32 critic_name">
          <a href="/critics/brian-grubb?f=null" class="bold articleLink critic__name" data-qa="review-critic-link">Brian Grubb</a>
          <br>
          <a class="critic__publication" href="/critics/source/501?f=null" data-qa="review-publication">Uproxx</a>
        </div>
      </div>
      <div class="col-xs-16 review_container">
        <div class="review_icon icon small fresh"></div>
        <div class="review_area">
          <div class="critic__review-date subtle small" data-qa="review-date">Oct 31, 2018</div>
          <div class="review_desc">
            <div class="critic__review-quote" data-qa="review-quote">
              House of Cards is off to a much better start this season, thanks in large part to the notable subtraction and subsequent elevation of its stars.
            </div>
            <div class="small subtle">
              <a href="https://uproxx.com/tv/house-of-cards-season-6-review/">Full Review</a>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="row review_table_row" data-qa="review-item">
      <div class="col-xs-8 critic-info">
        <div class="col-sm-7 col-xs-16 critic_img">
          <img class="critic_thumb" src="/assets/default2.png" width="50px" height="50px">
        </div>
        <div class="col-sm-17 col-xs-32 critic_name">
          <a href="/critics/carlos-valladares?f=null" class="bold articleLink critic__name" data-qa="review-critic-link">Carlos Valladares</a>
          <br>
          <a class="critic__publication" href="/critics/source/402?f=null" data-qa="review-publication">San Francisco Chronicle</a>
          <rt-icon-top-critic class="small"></rt-icon-top-critic>
        </div>
      </div>
      <div class="col-xs-16 review_container">
        <div class="review_icon icon small rotten"></div>
        <div class="review_area">
          <div class="critic__review-date subtle small" data-qa="review-date">Oct 31, 2018</div>
          <div class="review_desc">
            <div class="critic__review-quote" data-qa="review-quote">
              As the first made-to-binge show is finally over, we turn to its less high-falutin' spawn to release us from the chokeholds of binge-era mediocrity.
            </div>
            <div class="small subtle">
              <a href="https://datebook.sfchronicle.com/movies-tv/about-time-the-deck-crumbles">Full Review</a> | Original Score: 1/5
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="row review_table_row" data-qa="review-item">
      <div class="col-xs-8 critic-info">
        <div class="col-sm-7 col-xs-16 critic_img">
          <img class="critic_thumb" src="/assets/default3.png" width="50px" height="50px">
        </div>
        <div class="col-sm-17 col-xs-32 critic_name">
          <a href="/critics/rob-owen?f=null" class="bold articleLink critic__name" data-qa="review-critic-link">Rob Owen</a>
          <br>
          <a class="critic__publication" href="/critics/source/318?f=null" data-qa="review-publication">Pittsburgh Post-Gazette</a>
        </div>
      </div>
      <div class="col-xs-16 review_container">
        <div class="review_icon icon small fresh"></div>
        <div class="review_area">
          <div class="critic__review-date subtle small" data-qa="review-date">Oct 31, 2018</div>
          <div class="review_desc">
            <div class="critic__review-quote" data-qa="review-quote">
              Claire as the lead offers a different perspective, a worthy way to end a series that launched hundreds of other shows.
            </div>
            <div class="small subtle">
              <a href="https://www.post-gazette.com/ae/tv-radio/2018/10/31/house-of-cards">Full Review</a>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="row review_table_row" data-qa="review-item">
      <div class="col-xs-8 critic-info">
        <div class="col-sm-7 col-xs-16 critic_img">
          <img class="critic_thumb" src="/assets/default4.png" width="50px" height="50px">
        </div>
        <div class="col-sm-17 col-xs-32 critic_name">
          <a href="/critics/robert-rorke?f=null" class="bold articleLink critic__name" data-qa="review-critic-link">Robert Rorke</a>
          <br>
          <a class="critic__publication" href="/critics/source/204?f=null" data-qa="review-publication">New York Post</a>
          <rt-icon-top-critic class="small"></rt-icon-top-critic>
        </div>
      </div>
      <div class="col-xs-16 review_container">
        <div class="review_icon icon small fresh"></div>
        <div class="review_area">
          <div class="critic__review-date subtle small" data-qa="review-date">Oct 31, 2018</div>
          <div class="review_desc">
            <div class="critic__review-quote" data-qa="review-quote">
              While serving up a new batch of so-so operatives to vex Claire, the best thing about the final episodes of "House of Cards" is the return of several ghosts of Underwood administrations past.
            </div>
            <div class="small subtle">
              <a href="https://nypost.com/2018/10/31/house-of-cards-season-6-review/">Full Review</a> | Original Score: 3/4
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="row review_table_row" data-qa="review-item">
      <div class="col-xs-8 critic-info">
        <div class="col-sm-7 col-xs-16 critic_img">
          <img class="critic_thumb" src="/assets/default5.png" width="50px" height="50px">
        </div>
        <div class="col-sm-17 col-xs-32 critic_name">
          <a href="/critics/verne-gay?f=null" class="bold articleLink critic__name" data-qa="review-critic-link">Verne Gay</a>
          <br>
          <a class="critic__publication" href="/critics/source/109?f=null" data-qa="review-publication">Newsday</a>
          <rt-icon-top-critic class="small"></rt-icon-top-critic>
        </div>
      </div>
      <div class="col-xs-16 review_container">
        <div class="review_icon icon small fresh"></div>
        <div class="review_area">
          <div class="critic__review-date subtle small" data-qa="review-date">Oct 31, 2018</div>
          <div class="review_desc">
            <div class="critic__review-quote" data-qa="review-quote">
              Claire's turn and she makes it count.
            </div>
            <div class="small subtle">
              <a href="https://www.newsday.com/entertainment/tv/house-of-cards-review">Full Review</a> | Original Score: 3.5/4
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</div>
</body>
</html>
"""

ISOM_EXAMS_HTML = """<!DOCTYPE html>
<html lang="en">
<head><title>HKUST ISOM Final Exam Schedule</title></head>
<body>
<div id="classes">
  <div class="course">
    <div class="courseanchor"><a name="ISOM1400"></a></div>
    <div class="subject">ISOM 1400 - AI Literacy for Business</div>
    <table class="sections">
      <tbody>
        <tr><th>&nbsp;</th><th>Section</th><th>Instructor</th><th>No. of Students</th><th>Date</th><th>Time</th><th>Venue</th><th>Remarks</th></tr>
        <tr class="newsect secteven">
          <td></td><td>L1</td>
          <td class="instructor"><a href="/inst/meng">MENG, Zhaoli</a></td>
          <td class="lecture">62</td>
          <td class="date">16-Dec-2026</td>
          <td class="time">04:30PM - 06:30PM</td>
          <td class="venue">G001, CYT Bldg<br>G002, CYT Bldg</td>
          <td class="remarks"></td>
        </tr>
      </tbody>
    </table>
  </div>

  <div class="course">
    <div class="courseanchor"><a name="ISOM2500"></a></div>
    <div class="subject">ISOM 2500 - Business Statistics</div>
    <table class="sections">
      <tbody>
        <tr><th>&nbsp;</th><th>Section</th><th>Instructor</th><th>No. of Students</th><th>Date</th><th>Time</th><th>Venue</th><th>Remarks</th></tr>
        <tr class="newsect secteven">
          <td></td><td>L1</td>
          <td class="instructor"><a href="/inst/chu">CHU, Wai Shing</a></td>
          <td class="lecture">95</td>
          <td class="date">15-Dec-2026</td>
          <td class="time">08:30AM - 10:30AM</td>
          <td class="venue">S H Ho Sports Hall</td>
          <td class="remarks"></td>
        </tr>
      </tbody>
    </table>
  </div>

  <div class="course">
    <div class="courseanchor"><a name="ISOM3330"></a></div>
    <div class="subject">ISOM 3330 - Data Visualization and Visual Analytics</div>
    <table class="sections">
      <tbody>
        <tr><th>&nbsp;</th><th>Section</th><th>Instructor</th><th>No. of Students</th><th>Date</th><th>Time</th><th>Venue</th><th>Remarks</th></tr>
        <tr class="newsect secteven">
          <td></td><td>L1</td>
          <td class="instructor"><a href="/inst/wang">WANG, Jiying</a></td>
          <td class="lecture">70</td>
          <td class="date empty">-</td>
          <td class="time empty">-</td>
          <td class="venue empty">-</td>
          <td class="remarks">Exam Arranged By Instructor</td>
        </tr>
      </tbody>
    </table>
  </div>

  <div class="course">
    <div class="courseanchor"><a name="ISOM3400"></a></div>
    <div class="subject">ISOM 3400 - Business Applications Development in Python</div>
    <table class="sections">
      <tbody>
        <tr><th>&nbsp;</th><th>Section</th><th>Instructor</th><th>No. of Students</th><th>Date</th><th>Time</th><th>Venue</th><th>Remarks</th></tr>
        <tr class="newsect secteven">
          <td></td><td>L1</td>
          <td class="instructor"><a href="/inst/kwok">KWOK, James Sai Ho</a></td>
          <td class="lecture">68</td>
          <td class="date">12-Dec-2026</td>
          <td class="time">09:00AM - 11:00AM</td>
          <td class="venue">LG1 Table Tennis Room</td>
          <td class="remarks"></td>
        </tr>
        <tr class="newsect sectodd">
          <td></td><td>L2</td>
          <td class="instructor"><a href="/inst/jia">JIA, Jia</a></td>
          <td class="lecture">70</td>
          <td class="date">12-Dec-2026</td>
          <td class="time">09:00AM - 11:00AM</td>
          <td class="venue">LG1 Table Tennis Room</td>
          <td class="remarks"></td>
        </tr>
      </tbody>
    </table>
  </div>

  <div class="course">
    <div class="courseanchor"><a name="ISOM4720"></a></div>
    <div class="subject">ISOM 4720 - Simulation in Business and Management</div>
    <table class="sections">
      <tbody>
        <tr><th>&nbsp;</th><th>Section</th><th>Instructor</th><th>No. of Students</th><th>Date</th><th>Time</th><th>Venue</th><th>Remarks</th></tr>
        <tr class="newsect secteven">
          <td></td><td>L1</td>
          <td class="instructor"><a href="/inst/chan">CHAN, Chi Wai</a></td>
          <td class="lecture">55</td>
          <td class="date">14-Dec-2026</td>
          <td class="time">12:30PM - 03:30PM</td>
          <td class="venue">G005, LSK Bldg<br>G010, LSK Bldg<br>G021, LSK Bldg</td>
          <td class="remarks"></td>
        </tr>
      </tbody>
    </table>
  </div>

  <div class="course">
    <div class="courseanchor"><a name="ISOM5020"></a></div>
    <div class="subject">ISOM 5020 - Information and Technology Management</div>
    <table class="sections">
      <tbody>
        <tr><th>&nbsp;</th><th>Section</th><th>Instructor</th><th>No. of Students</th><th>Date</th><th>Time</th><th>Venue</th><th>Remarks</th></tr>
        <tr class="newsect secteven">
          <td></td><td>L1</td>
          <td class="instructor"><a href="/inst/lee">LEE, Kar Yan</a></td>
          <td class="lecture">45</td>
          <td class="date">18-Dec-2026</td>
          <td class="time">06:30PM - 08:30PM</td>
          <td class="venue">LSK 2003</td>
          <td class="remarks">Postgraduate Course</td>
        </tr>
      </tbody>
    </table>
  </div>
</div>
</body>
</html>
"""

COUNTRIES_HTML = """<!DOCTYPE html>
<html lang="en">
<head><title>Countries of the World</title></head>
<body>
<section id="countries">
  <div class="container">
    <div class="row">
      <div class="col-md-4 country">
        <h3 class="country-name">Andorra</h3>
        <div class="country-info">
          <strong>Capital:</strong> <span class="country-capital">Andorra la Vella</span><br/>
          <strong>Population:</strong> <span class="country-population">84000</span><br/>
          <strong>Area (km<sup>2</sup>):</strong> <span class="country-area">468.0</span><br/>
        </div>
      </div>
      <div class="col-md-4 country">
        <h3 class="country-name">United Arab Emirates</h3>
        <div class="country-info">
          <strong>Capital:</strong> <span class="country-capital">Abu Dhabi</span><br/>
          <strong>Population:</strong> <span class="country-population">4975593</span><br/>
          <strong>Area (km<sup>2</sup>):</strong> <span class="country-area">82880.0</span><br/>
        </div>
      </div>
      <div class="col-md-4 country">
        <h3 class="country-name">Japan</h3>
        <div class="country-info">
          <strong>Capital:</strong> <span class="country-capital">Tokyo</span><br/>
          <strong>Population:</strong> <span class="country-population">127288000</span><br/>
          <strong>Area (km<sup>2</sup>):</strong> <span class="country-area">377835.0</span><br/>
        </div>
      </div>
      <div class="col-md-4 country">
        <h3 class="country-name">Singapore</h3>
        <div class="country-info">
          <strong>Capital:</strong> <span class="country-capital">Singapore</span><br/>
          <strong>Population:</strong> <span class="country-population">4701069</span><br/>
          <strong>Area (km<sup>2</sup>):</strong> <span class="country-area">692.7</span><br/>
        </div>
      </div>
      <div class="col-md-4 country">
        <h3 class="country-name">Switzerland</h3>
        <div class="country-info">
          <strong>Capital:</strong> <span class="country-capital">Bern</span><br/>
          <strong>Population:</strong> <span class="country-population">7581000</span><br/>
          <strong>Area (km<sup>2</sup>):</strong> <span class="country-area">41290.0</span><br/>
        </div>
      </div>
    </div>
  </div>
</section>
</body>
</html>
"""

ECOMMERCE_CATALOG_HTML = """<!DOCTYPE html>
<html lang="en">
<head><title>TechHub HK Storefront</title></head>
<body>
<div class="catalog-wrapper">
  <div class="product-card" data-sku="SKU-101">
    <span class="badge category">Laptops</span>
    <h2 class="product-title"><a href="/products/macbook-air-m3">MacBook Air 13" M3</a></h2>
    <div class="pricing">
      <span class="price-current" data-currency="HKD">8999</span>
      <span class="price-old">9499</span>
    </div>
    <p class="stock-status in-stock">In Stock (14 units)</p>
    <div class="rating" data-score="4.8">4.8 / 5 (210 reviews)</div>
  </div>

  <div class="product-card" data-sku="SKU-102">
    <span class="badge category">Accessories</span>
    <h2 class="product-title"><a href="/products/mx-master-3s">Logitech MX Master 3S</a></h2>
    <div class="pricing">
      <span class="price-current" data-currency="HKD">799</span>
    </div>
    <p class="stock-status in-stock">In Stock (42 units)</p>
    <div class="rating" data-score="4.9">4.9 / 5 (540 reviews)</div>
  </div>

  <div class="product-card" data-sku="SKU-103">
    <span class="badge category">Monitors</span>
    <h2 class="product-title"><a href="/products/dell-u2723qe">Dell UltraSharp 27 4K</a></h2>
    <div class="pricing">
      <span class="price-current" data-currency="HKD">4590</span>
      <span class="price-old">5190</span>
    </div>
    <p class="stock-status out-of-stock">Out of Stock</p>
    <div class="rating" data-score="4.6">4.6 / 5 (98 reviews)</div>
  </div>

  <div class="product-card" data-sku="SKU-104">
    <span class="badge category">Laptops</span>
    <h2 class="product-title"><a href="/products/thinkpad-x1">ThinkPad X1 Carbon Gen 12</a></h2>
    <div class="pricing">
      <span class="price-current" data-currency="HKD">12490</span>
    </div>
    <p class="stock-status in-stock">In Stock (5 units)</p>
    <div class="rating" data-score="4.7">4.7 / 5 (64 reviews)</div>
  </div>

  <div class="product-card" data-sku="SKU-105">
    <span class="badge category">Accessories</span>
    <h2 class="product-title"><a href="/products/keychron-k2">Keychron K2 Pro Mechanical Keyboard</a></h2>
    <div class="pricing">
      <span class="price-current" data-currency="HKD">698</span>
      <span class="price-old">780</span>
    </div>
    <p class="stock-status in-stock">In Stock (19 units)</p>
    <div class="rating" data-score="4.5">4.5 / 5 (132 reviews)</div>
  </div>
</div>
</body>
</html>
"""

HTML_FIXTURE_CATALOG = {
    "critic_reviews": ("TV Series Critic Reviews (Exam Sample Q1)", CRITIC_REVIEWS_HTML),
    "isom_exams": ("HKUST ISOM Exam Schedule (Lab 10)", ISOM_EXAMS_HTML),
    "countries": ("Countries of the World (Topic 6)", COUNTRIES_HTML),
    "ecommerce": ("TechHub HK Storefront (Original Business Scenario)", ECOMMERCE_CATALOG_HTML),
    "sample": ("Sample HTML Page (Topic 6 Basics)", SAMPLE_HTML),
}

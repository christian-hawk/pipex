import { ComponentFixture, TestBed } from '@angular/core/testing';

import { NewCompassHome } from './new-compass-home';

describe('NewCompassHome', () => {
  let component: NewCompassHome;
  let fixture: ComponentFixture<NewCompassHome>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [NewCompassHome]
    })
    .compileComponents();

    fixture = TestBed.createComponent(NewCompassHome);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});

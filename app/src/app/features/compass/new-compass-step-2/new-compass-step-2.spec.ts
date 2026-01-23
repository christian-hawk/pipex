import { ComponentFixture, TestBed } from '@angular/core/testing';

import { NewCompassStep2 } from './new-compass-step-2';

describe('NewCompassStep2', () => {
  let component: NewCompassStep2;
  let fixture: ComponentFixture<NewCompassStep2>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [NewCompassStep2]
    })
    .compileComponents();

    fixture = TestBed.createComponent(NewCompassStep2);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
